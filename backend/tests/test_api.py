"""실제 MongoDB가 필요하다(docker compose up -d). GitHub, LLM, MinIO는 가짜로 바꿔서 돌린다."""

import json
import threading
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient
from minio import Minio

from app.api import stories
from app.core.config import settings
from app.main import app
from app.schemas.history import Commit, CommitCluster, RepoHistory
from app.schemas.story import Character
from app.services import pipeline
from app.services.github import GitHubError, Repo
from app.services.storyteller import ChapterDraft, StoryFrame

BODY = {"repoUrl": "https://github.com/owner/repo"}


class FakeStorage(Minio):
    """업로드만 메모리에 하고, 링크는 진짜 클라이언트가 만든다."""

    def __init__(self):
        super().__init__(
            "localhost:9000",
            access_key="k",
            secret_key="s",
            secure=False,
            region="us-east-1",
        )
        self.files = {}

    def put_object(self, *, object_name, data, **kwargs):
        self.files[object_name] = data.read()


@pytest.fixture
def storage():
    return FakeStorage()


@pytest.fixture
def client(db, storage, monkeypatch):
    monkeypatch.setattr("app.main.create_storage", lambda: storage)
    with TestClient(app) as c:
        yield c


@pytest.fixture
def repo(monkeypatch):
    repo = Repo(owner="owner", name="repo", head_sha="a1b2c3", private=False)

    async def fake(owner, name, token):
        return repo

    monkeypatch.setattr(stories, "get_repo", fake)
    return repo


@pytest.fixture
def generation(monkeypatch):
    """파이프라인 단계를 가짜로 바꾸고, 몇 번 실행됐는지 센다."""
    runs = []
    commit = Commit(
        sha="a",
        message="fix",
        author="kim",
        committed_at=datetime(2026, 12, 11, tzinfo=UTC),
    )

    async def fetch_history(repo, token):
        runs.append(token)
        return RepoHistory(repo="owner/repo", commits=[commit])

    async def write_chapter(cluster, llm, **kwargs):
        return ChapterDraft(title="옛날 옛적에", content="호랑이가 살았어요")

    async def write_frame(history, chapters, llm, **kwargs):
        characters = [Character(login="kim", role="나무꾼")]
        return StoryFrame(
            title="404의 숲", characters=characters, moral="테스트를 쓰자"
        )

    async def draw_cut(chapter, characters, cut):
        return b"png"

    monkeypatch.setattr(pipeline, "fetch_history", fetch_history)
    monkeypatch.setattr(pipeline, "draw_cut", draw_cut)
    monkeypatch.setattr(
        pipeline, "cluster_commits", lambda h: [CommitCluster(commits=h.commits)]
    )
    monkeypatch.setattr(pipeline, "create_llm", lambda: None)

    async def summarize_cluster(cluster, llm):
        return []

    async def plan_story(history, clusters, facts, llm):
        return None

    monkeypatch.setattr(pipeline, "summarize_cluster", summarize_cluster)
    monkeypatch.setattr(pipeline, "plan_story", plan_story)
    monkeypatch.setattr(pipeline, "write_chapter", write_chapter)
    monkeypatch.setattr(pipeline, "write_frame", write_frame)
    return runs


def login(client, name="kim"):
    client.cookies.clear()
    client.post(
        "/api/signup",
        json={
            "password": "password1",
            "email": f"{name}@example.com",
            "nickname": name,
        },
    )
    r = client.post(
        "/api/signin", json={"email": f"{name}@example.com", "password": "password1"}
    )
    assert r.status_code == 200


def test_login_required(client, repo):
    assert client.post("/api/stories", json=BODY).status_code == 401
    assert client.get("/api/stories").status_code == 401
    assert client.get("/api/stories/x").status_code == 401
    assert client.get("/api/stories/x/events").status_code == 401


def test_create_then_read(client, db, storage, repo, generation):
    login(client)
    r = client.post("/api/stories", json=BODY)
    assert r.status_code == 202
    assert r.json()["status"] == "PENDING"
    story_id = r.json()["storyId"]

    key = f"stories/{story_id}/1/1.png"
    assert storage.files == {key: b"png"}
    assert db.stories.find_one()["chapters"][0]["imageKeys"] == [key]

    story = client.get(f"/api/stories/{story_id}").json()
    [url] = story["chapters"][0].pop("images")
    assert url.startswith(f"http://localhost:9000/{settings.minio_bucket}/{key}?")
    expected = {
        "storyId": story_id,
        "status": "DONE",
        "title": "404의 숲",
        "repo": {"owner": "owner", "name": "repo", "headSha": "a1b2c3"},
        "characters": [{"login": "kim", "role": "나무꾼"}],
        "chapters": [
            {
                "order": 1,
                "title": "옛날 옛적에",
                "period": "2026-12-11 ~ 2026-12-11",
                "commitCount": 1,
                "content": "호랑이가 살았어요",
            }
        ],
        "moral": "테스트를 쓰자",
    }
    assert story == expected
    [item] = client.get("/api/stories").json()
    assert item["storyId"] == story_id
    assert "chapters" not in item

    client.cookies.clear()
    shared = client.get(f"/api/stories/{story_id}/share").json()
    assert len(shared["chapters"][0].pop("images")) == 1
    assert shared == expected


def test_failed_image_is_skipped(client, repo, generation, monkeypatch):
    login(client)

    async def draw_cut(chapter, characters, cut):
        if cut == 2:
            raise RuntimeError
        return b"png"

    monkeypatch.setattr(pipeline, "CUTS_PER_CHAPTER", 3)
    monkeypatch.setattr(pipeline, "draw_cut", draw_cut)
    story_id = client.post("/api/stories", json=BODY).json()["storyId"]
    story = client.get(f"/api/stories/{story_id}").json()
    assert story["status"] == "DONE"
    images = story["chapters"][0]["images"]
    assert [url.split("?")[0][-5:] for url in images] == ["1.png", "3.png"]


def read_events(response):
    lines = response.text.splitlines()
    return [json.loads(line.removeprefix("data: ")) for line in lines if line.startswith("data: ")]


def test_events_of_finished_story_send_it_once(client, repo, generation):
    login(client)
    story_id = client.post("/api/stories", json=BODY).json()["storyId"]
    r = client.get(f"/api/stories/{story_id}/events")
    assert r.headers["content-type"].startswith("text/event-stream")
    assert read_events(r) == [client.get(f"/api/stories/{story_id}").json()]

    login(client, "lee")
    assert client.get(f"/api/stories/{story_id}/events").status_code == 404


def test_events_are_sent_only_on_change(client, db, repo, generation, monkeypatch):
    monkeypatch.setattr(stories, "WATCH_INTERVAL", 0.02)
    login(client)
    story_id = client.post("/api/stories", json=BODY).json()["storyId"]
    key = f"stories/{story_id}/1/1.png"

    def update(**fields):
        db.stories.update_one({"_id": story_id}, {"$set": fields})

    update(**{"status": "DRAWING", "chapters.0.imageKeys": []})
    timers = [
        threading.Timer(0.3, update, kwargs={"chapters.0.imageKeys": [key]}),
        threading.Timer(0.6, update, kwargs={"status": "DONE"}),
    ]
    for timer in timers:
        timer.start()
    events = read_events(client.get(f"/api/stories/{story_id}/events"))
    seen = [(e["status"], len(e["chapters"][0]["images"])) for e in events]
    assert seen == [("DRAWING", 0), ("DRAWING", 1), ("DONE", 1)]


def test_same_commit_reuses_story_per_user(client, repo, generation):
    login(client, "kim")
    first = client.post("/api/stories", json=BODY).json()["storyId"]

    login(client, "lee")
    assert client.get("/api/stories").json() == []
    assert client.get(f"/api/stories/{first}").status_code == 404
    assert client.post("/api/stories", json=BODY).json() == {
        "storyId": first,
        "status": "DONE",
    }
    assert len(client.get("/api/stories").json()) == 1
    assert len(generation) == 1

    repo.head_sha = "d4e5f6"
    assert client.post("/api/stories", json=BODY).json()["storyId"] != first
    assert len(generation) == 2


def test_failed_story_is_retried(client, repo, generation, monkeypatch):
    login(client)
    with monkeypatch.context() as m:
        m.setattr(pipeline, "cluster_commits", lambda h: 1 / 0)
        story_id = client.post("/api/stories", json=BODY).json()["storyId"]
        assert client.get(f"/api/stories/{story_id}").json()["status"] == "FAILED"
        assert client.get(f"/api/stories/{story_id}/share").status_code == 404
    assert client.post("/api/stories", json=BODY).json()["storyId"] == story_id
    assert client.get(f"/api/stories/{story_id}").json()["status"] == "DONE"


def test_private_story_can_be_shared_and_token_is_not_stored(
    client, db, repo, generation
):
    login(client)
    repo.private = True
    body = BODY | {"githubToken": "ghp_secret"}
    story_id = client.post("/api/stories", json=body).json()["storyId"]
    assert generation == ["ghp_secret"]
    assert "ghp_secret" not in str(db.stories.find_one())

    client.cookies.clear()
    assert client.get(f"/api/stories/{story_id}").status_code == 401
    assert client.get(f"/api/stories/{story_id}/share").status_code == 200


def test_repo_access_is_checked_even_when_cached(client, repo, generation, monkeypatch):
    login(client)
    client.post("/api/stories", json=BODY)

    async def denied(owner, name, token):
        raise GitHubError(404, "없음")

    monkeypatch.setattr(stories, "get_repo", denied)
    assert client.post("/api/stories", json=BODY).status_code == 404


@pytest.mark.parametrize(
    "url",
    ["https://example.com/a/b", "https://github.com/a", "https://github.com/a/.."],
)
def test_rejects_non_repo_urls(client, url):
    login(client)
    assert client.post("/api/stories", json={"repoUrl": url}).status_code == 422
