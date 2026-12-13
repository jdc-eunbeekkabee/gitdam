import asyncio
import json
from datetime import UTC, datetime

import httpx
import pytest

from app.llm.base import ResponseTruncatedError
from app.llm.openrouter import OpenRouterClient
from app.schemas.history import Commit, CommitCluster, RepoHistory
from app.services.clustering import cluster_commits
from app.services.github import CollectedHistory
from app.services.story_settings import pick_workplaces
from app.services.storyteller import (
    THEME_BASES,
    _position_rules,
    _used_expressions,
    plan_story,
    summarize_cluster,
    write_chapter,
)


def commits(n):
    return [
        Commit(
            sha=str(i),
            message=f"feat: change {i}",
            author="dev",
            committed_at=datetime(2026, 1, 1, tzinfo=UTC),
        )
        for i in range(n)
    ]


def test_all_commits_assigned_once_and_bounded_chapters():
    history = RepoHistory(repo="a/b", commits=commits(2000))
    clusters = cluster_commits(history)
    assert 10 <= len(clusters) <= 15
    assert [c.sha for group in clusters for c in group.commits] == [
        c.sha for c in history.commits
    ]


def test_interleaved_prs_are_not_split_or_reordered():
    history = CollectedHistory(
        repo="a/b",
        commits=commits(6),
        events=[
            {"event_id": "p1", "commit_shas": ["0", "3"]},
            {"event_id": "p2", "commit_shas": ["1", "2"]},
            {"event_id": "p3", "commit_shas": ["4", "5"]},
        ],
    )
    groups = cluster_commits(history)
    assert [[c.sha for c in g.commits] for g in groups] == [
        ["0", "1", "2", "3"],
        ["4", "5"],
    ]


def test_empty_history_rejected_and_short_history_not_padded():
    with pytest.raises(ValueError):
        cluster_commits(RepoHistory(repo="a/b"))
    assert len(cluster_commits(RepoHistory(repo="a/b", commits=commits(2)))) == 2


def test_duplicate_event_membership_rejected():
    history = CollectedHistory(
        repo="a/b",
        commits=commits(2),
        events=[
            {"event_id": "a", "commit_shas": ["0"]},
            {"event_id": "b", "commit_shas": ["0"]},
        ],
    )
    with pytest.raises(ValueError):
        cluster_commits(history)


class FakeLLM:
    def __init__(self):
        self.inputs = []
        self.model = "test-model"
        self.usage = []

    async def generate(self, *, system, prompt):
        value = json.loads(prompt)
        self.inputs.append(value)
        if "sources" in value:
            return json.dumps(
                {
                    "facts": [
                        {
                            "statement": "기능 추가 기록",
                            "source_ids": [s["id"] for s in value["sources"]],
                        }
                    ]
                }
            )
        if "bases" in value:
            return json.dumps(
                {
                    "candidates": [
                        {
                            "basis": basis,
                            "theme": f"{basis} 이야기",
                            "workplace": next(iter(value["workplaces"])),
                            "likeness": "손님을 건네 준다",
                            "central_object": "뱃삯 장부",
                            "evidence": "기능 추가 기록",
                        }
                        for basis in value["bases"]
                    ]
                }
            )
        if "chapters" in value:
            return json.dumps(
                {
                    "title": "도깨비의 기록",
                    "setting": "산골 마을",
                    "characters": [{"login": "dev", "role": "지도 장인"}],
                    "moral": "함께 가꾸기",
                    "term_mapping": {},
                    "purpose": "길을 찾아 주는 서비스",
                    "theme_basis": "목적",
                    "premise": "마을의 길을 잇는 일",
                    "outline": [
                        {
                            "title": f"장 {i}",
                            "scene": f"장면 {i}",
                            "change": f"변화 {i}",
                        }
                        for i in range(len(value["chapters"]))
                    ],
                }
            )
        return json.dumps(
            {
                "title": value["title"],
                "content": "옛날 옛적, 장인이 새 길을 그렸답니다.",
            }
        )


def test_summary_plan_and_chapter_share_context_and_all_long_text():
    async def run():
        history = RepoHistory(repo="a/b", commits=commits(2))
        history.commits[0].message = "x" * 25001
        clusters = cluster_commits(history)
        llm = FakeLLM()
        facts = [await summarize_cluster(clusters[0], llm)]
        pieces = [s["content"] for p in llm.inputs for s in p["sources"]]
        facts.append(await summarize_cluster(clusters[1], llm))
        assert "".join(pieces) == history.commits[0].message
        plan = await plan_story(history, clusters, facts, llm)
        chapter = await write_chapter(
            clusters[1], llm, plan=plan, facts=facts[1], order=2, previous="앞 장의 끝"
        )
        assert chapter.content
        assert llm.inputs[-1]["previous_ending"] == "앞 장의 끝"
        assert llm.inputs[-1]["story_plan"]["characters"] == ["지도 장인"]
        assert llm.inputs[-1]["story_so_far"] == ["장면 0"]
        assert llm.inputs[-1]["current_scene"] == "장면 1"
        assert llm.inputs[-1]["change"] == "변화 1"
        assert llm.inputs[-1]["next_scene"] is None

    asyncio.run(run())


def test_model_cites_short_ids_and_facts_keep_original_ids():
    sha = "5ceda06b3725166af67325e28041c9b4fe96087c"
    cluster = CommitCluster(commits=commits(2))
    cluster.commits[1].sha = sha
    llm = FakeLLM()
    facts = asyncio.run(summarize_cluster(cluster, llm))
    assert [s["id"] for s in llm.inputs[0]["sources"]] == ["s1", "s2"]
    assert facts[0]["source_ids"] == ["commit:0", f"commit:{sha}"]


@pytest.mark.parametrize("key", ["content", "name"])
def test_fact_with_renamed_statement_key_is_accepted(key):
    class Renamed:
        async def generate(self, **kwargs):
            return json.dumps({"facts": [{key: "길을 추가", "source_ids": ["s1"]}]})

    facts = asyncio.run(summarize_cluster(CommitCluster(commits=commits(1)), Renamed()))
    assert facts == [{"statement": "길을 추가", "source_ids": ["commit:0"]}]


def test_format_error_names_the_field_without_the_response():
    class Wrong:
        async def generate(self, *, system, prompt):
            if "theme_candidates" in json.loads(prompt):
                return json.dumps({"title": "새어 나가면 안 되는 본문"})
            return await FakeLLM().generate(system=system, prompt=prompt)

    history = RepoHistory(repo="a/b", commits=commits(1))
    with pytest.raises(ValueError, match="characters: missing") as error:
        asyncio.run(plan_story(history, cluster_commits(history), [[]], Wrong()))
    assert "새어 나가면" not in str(error.value)


def test_truncated_response_is_requested_again_shorter():
    class Long:
        prompts = ()

        async def generate(self, *, system, prompt):
            self.prompts += (json.loads(prompt),)
            if len(self.prompts) == 1:
                raise ResponseTruncatedError("잘림")
            return json.dumps(
                {"facts": [{"statement": "길을 추가", "source_ids": ["s1"]}]}
            )

    llm = Long()
    facts = asyncio.run(summarize_cluster(CommitCluster(commits=commits(1)), llm))
    assert facts[0]["statement"] == "길을 추가"
    assert "잘렸습니다" in llm.prompts[1]["validation_error"]


def test_fake_evidence_rejected_after_one_repair():
    class Bad:
        calls = 0

        async def generate(self, **kwargs):
            self.calls += 1
            return json.dumps(
                {"facts": [{"statement": "fake", "source_ids": ["unknown"]}]}
            )

    llm = Bad()
    with pytest.raises(ValueError, match="검증 실패: 사실 요약 근거 오류"):
        asyncio.run(summarize_cluster(CommitCluster(commits=commits(1)), llm))
    assert llm.calls == 2


def test_plan_receives_readme_intro_without_badges():
    history = CollectedHistory(
        repo="a/b",
        commits=commits(1),
        repository={
            "readme": "# 길잡이\n\n![Java](https://img/java)\n"
            "[![CI](https://img/ci)](https://ci)\n<p>길을 찾아 주는 서비스</p>"
        },
    )
    llm = FakeLLM()
    asyncio.run(plan_story(history, cluster_commits(history), [[]], llm))
    assert (
        llm.inputs[0]["readme_purpose_reference_only"]
        == "# 길잡이\n길을 찾아 주는 서비스"
    )


def test_plan_chooses_from_one_theme_per_basis():
    history = RepoHistory(repo="a/b", commits=commits(1))
    llm = FakeLLM()
    asyncio.run(plan_story(history, cluster_commits(history), [[]], llm))
    candidates = llm.inputs[-1]["theme_candidates"]
    assert [c["basis"] for c in candidates] == list(THEME_BASES)


def test_workplaces_differ_by_repo_but_stay_fixed_for_the_same_commit():
    first = pick_workplaces("a/b:1")
    assert len(first) == 16
    assert first == pick_workplaces("a/b:1")
    assert first != pick_workplaces("c/d:1")


def test_character_who_is_not_a_contributor_is_dropped():
    class Planner(FakeLLM):
        async def generate(self, *, system, prompt):
            plan = json.loads(await super().generate(system=system, prompt=prompt))
            if "characters" in plan:
                plan["characters"].append({"login": "하늬", "role": "조연"})
            return json.dumps(plan)

    history = RepoHistory(repo="a/b", commits=commits(1))
    plan = asyncio.run(plan_story(history, cluster_commits(history), [[]], Planner()))
    assert [c.login for c in plan.characters] == ["dev"]


def test_used_expressions_lists_only_phrases_written_twice():
    previous = "마당의 널과 표를 다시 짰어요. 마당의 널과 표를 옮겼어요."
    assert _used_expressions(previous) == ["마당의 널과 표를"]


def test_only_last_chapter_concludes_the_story():
    first, middle, last = (" ".join(_position_rules(n, 3)) for n in (1, 2, 3))
    assert "소개하고" in first and "이어서" not in first
    assert "이어서" in middle and "끝맺거나" in middle
    assert "마무리하세요" in last
    assert "마무리하세요" not in first + middle


def test_chapter_repeating_earlier_text_is_rewritten():
    old = "다솜은 산지기 돌쇠를 찾아가 길을 물었어요."

    class Writer:
        def __init__(self):
            self.inputs = []

        async def generate(self, *, system, prompt):
            self.inputs.append(json.loads(prompt))
            return (
                f"{old} 문이 열렸어요." if len(self.inputs) == 1 else "새벽이 왔어요."
            )

    writer = Writer()
    result = asyncio.run(
        write_chapter(CommitCluster(commits=commits(1)), writer, facts=[], previous=old)
    )
    assert result.content == "새벽이 왔어요."
    assert "돌쇠를 찾아가 길을" in writer.inputs[1]["reused_expressions"]


def test_rewrite_stops_after_two_tries_and_keeps_the_text():
    old = "다솜은 산지기 돌쇠를 찾아가 길을 물었어요."

    class Copier:
        calls = 0

        async def generate(self, **kwargs):
            self.calls += 1
            return old

    writer = Copier()
    result = asyncio.run(
        write_chapter(CommitCluster(commits=commits(1)), writer, facts=[], previous=old)
    )
    assert result.content == old
    assert writer.calls == 3


def test_technical_identifier_in_prose_is_repaired():
    class Writer:
        calls = 0

        async def generate(self, *, system, prompt):
            self.calls += 1
            if self.calls == 1:
                return json.dumps(
                    {"title": "첫 장", "content": "Next.js를 만들었답니다."}
                )
            assert "validation_error" in json.loads(prompt)
            return json.dumps(
                {"title": "첫 장", "content": "도깨비 장인이 새 길을 그렸답니다."}
            )

    writer = Writer()
    result = asyncio.run(
        write_chapter(CommitCluster(commits=commits(1)), writer, facts=[])
    )
    assert "Next.js" not in result.content
    assert writer.calls == 2


def test_singleton_json_array_and_escaped_paragraphs_are_normalized():
    class Writer:
        async def generate(self, **kwargs):
            return json.dumps(
                [{"title": "첫 장", "content": "옛날 옛적\\n도깨비가 살았답니다."}]
            )

    result = asyncio.run(
        write_chapter(CommitCluster(commits=commits(1)), Writer(), facts=[])
    )
    assert result.content == "옛날 옛적\n도깨비가 살았답니다."


@pytest.mark.parametrize(
    "finish,text", [("stop", "본문"), ("length", "일부"), ("stop", "")]
)
def test_openrouter_completion_validation(finish, text):
    def handle(request):
        assert request.headers["Authorization"] == "Bearer test-key"
        assert json.loads(request.content)["model"] == "test-model"
        return httpx.Response(
            200,
            json={
                "choices": [{"finish_reason": finish, "message": {"content": text}}],
                "usage": {"cost": 0.01},
            },
        )

    client = OpenRouterClient(
        api_key="test-key", model="test-model", transport=httpx.MockTransport(handle)
    )
    if finish == "stop" and text:
        assert asyncio.run(client.generate(system="system", prompt="prompt")) == text
        assert client.usage[0]["cost"] == 0.01
    else:
        reason = "한도에서 잘렸" if finish == "length" else "비어 있거나"
        with pytest.raises(RuntimeError, match=reason):
            asyncio.run(client.generate(system="system", prompt="prompt"))


def test_provider_error_does_not_leak_response():
    client = OpenRouterClient(
        api_key="test-key",
        model="test",
        transport=httpx.MockTransport(
            lambda r: httpx.Response(401, text="secret-response")
        ),
    )
    with pytest.raises(RuntimeError, match="HTTP 401") as error:
        asyncio.run(client.generate(system="s", prompt="p"))
    assert "secret-response" not in str(error.value)


def test_cli_resume_reuses_completed_text_and_rejects_changed_input(
    tmp_path, monkeypatch
):
    from types import SimpleNamespace

    from app.llm import generate_text

    source = tmp_path / "source"
    source.mkdir()
    (source / "manifest.json").write_text(
        json.dumps({"repository_id": "a/b", "snapshot_sha": "s"}), encoding="utf-8"
    )
    report = {
        "repository": {"owner": "a", "name": "b"},
        "collection": {"snapshot_sha": "s"},
        "commits": [{"sha": "0", "sequence_index": 0}],
        "documents": [
            {
                "document_id": "commit:0",
                "content": "feat: 길 추가",
                "author": "dev",
                "date": "2026-01-01T00:00:00Z",
            }
        ],
        "pull_requests": [],
        "issues": [],
    }
    models = []

    def model(**kwargs):
        llm = FakeLLM()
        models.append(llm)
        return llm

    monkeypatch.setattr(generate_text, "OpenRouterClient", model)
    monkeypatch.setattr(
        generate_text, "settings", lambda: {"OPENROUTER_MODEL": "test-model"}
    )
    monkeypatch.setattr(
        generate_text, "HandoffDataset", lambda *a, **kw: SimpleNamespace(report=report)
    )
    output = tmp_path / "book"
    asyncio.run(generate_text.generate(str(source), output))
    assert (output / "novel.txt").read_text(encoding="utf-8").strip()
    asyncio.run(generate_text.generate(str(source), output, resume=True))
    assert not models[-1].inputs
    report["documents"][0]["content"] = "다른 입력"
    with pytest.raises(ValueError, match="일치"):
        asyncio.run(generate_text.generate(str(source), output, resume=True))
    assert not models[-1].inputs
