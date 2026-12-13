import asyncio
import json
from datetime import UTC, datetime
from types import SimpleNamespace

from app.schemas.history import Commit, RepoHistory
from app.services import pipeline


class MemoryStories:
    def __init__(self):
        self.saved = []

    async def update_one(self, query, update):
        self.saved.append(update)


class Model:
    def __init__(self, invalid=False):
        self.invalid = invalid

    async def generate(self, *, system, prompt):
        value = json.loads(prompt)
        if self.invalid:
            return "{}"
        if "sources" in value:
            return json.dumps(
                {
                    "facts": [
                        {
                            "statement": "기능 추가 기록",
                            "source_ids": [value["sources"][0]["id"]],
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
                    "title": "장인의 지도",
                    "setting": "산골 마을",
                    "characters": [],
                    "moral": "함께 가꾸기",
                    "term_mapping": {},
                    "purpose": "길을 찾아 주는 서비스",
                    "theme_basis": "목적",
                    "premise": "마을의 길을 잇는 일",
                    "outline": [
                        {
                            "title": "처음",
                            "scene": "첫 길을 그린다",
                            "change": "길이 생긴다",
                        },
                        {
                            "title": "다음",
                            "scene": "길을 이어 그린다",
                            "change": "이어진다",
                        },
                    ],
                }
            )
        return json.dumps(
            {
                "title": value["title"],
                "content": "장인은 마을의 길을 하나씩 그렸답니다.",
            }
        )


def setup(monkeypatch, invalid=False):
    async def collect(repo, token):
        return RepoHistory(
            repo="a/b",
            commits=[
                Commit(
                    sha=str(i),
                    author="dev",
                    message="feat: 길 추가",
                    committed_at=datetime(2026, 1, 1, tzinfo=UTC),
                )
                for i in range(2)
            ],
        )

    monkeypatch.setattr(pipeline, "fetch_history", collect)
    monkeypatch.setattr(pipeline, "create_llm", lambda: Model(invalid))
    return SimpleNamespace(stories=MemoryStories())


def test_real_text_stages_persist_chapters_before_drawing(monkeypatch):
    db = setup(monkeypatch)

    async def drawing(db, storage, story_id, chapters, characters):
        assert len(chapters) == 2
        assert any("chapters" in save.get("$set", {}) for save in db.stories.saved)

    monkeypatch.setattr(pipeline, "_draw_chapters", drawing)
    asyncio.run(pipeline.generate_story(db, None, "story", None, None))
    fields = [save["$set"] for save in db.stories.saved]
    assert [f["status"] for f in fields if "status" in f] == [
        "COLLECTING",
        "SPLITTING",
        "WRITING",
        "DRAWING",
        "DONE",
    ]
    assert fields[-2]["title"] == "장인의 지도"
    final_chapters = [f["chapters"] for f in fields if "chapters" in f][-1]
    assert len(final_chapters) == 2
    assert final_chapters[1]["content"]
    assert sum(c["commitCount"] for c in final_chapters) == 2


def test_invalid_model_output_marks_failed_without_fabricated_text(monkeypatch):
    db = setup(monkeypatch, invalid=True)
    asyncio.run(pipeline.generate_story(db, None, "story", None, None))
    assert db.stories.saved[-1] == {"$set": {"status": "FAILED"}}
    assert not any("chapters" in save.get("$set", {}) for save in db.stories.saved)
