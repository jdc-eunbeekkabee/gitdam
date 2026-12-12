import asyncio
import threading

import pytest
from pydantic import HttpUrl

from app.services import github


@pytest.mark.parametrize("url", [
    "https://github.com/owner/repo", "https://github.com/owner/repo.git/",
    "https://www.github.com/owner/repo",
])
def test_repository_root_url(url):
    assert github.parse_repo_url(HttpUrl(url)) == ("owner", "repo")


@pytest.mark.parametrize("url", [
    "http://github.com/owner/repo", "https://github.com/owner/repo/tree/main",
    "https://user:secret@github.com/owner/repo", "https://github.com/owner/repo?token=x",
    "https://github.com/owner/repo#readme", "https://github.com:8443/owner/repo",
    "https://example.com/owner/repo",
])
def test_invalid_repository_url(url):
    with pytest.raises(github.GitHubError):
        github.parse_repo_url(HttpUrl(url))


def test_api_collection_uses_worker_pinned_sha_and_request_token(monkeypatch):
    main_thread = threading.get_ident()
    folders = []

    def collect(url, folder, **options):
        assert threading.get_ident() != main_thread
        assert url == "https://github.com/owner/repo"
        assert options == {"token": "request-token", "snapshot_sha": "fixed", "allow_private": True}
        assert folder.exists()
        folders.append(folder)
        return {
            "repository": {"owner": "owner", "name": "repo"},
            "commits": [{"sha": "b", "sequence_index": 1}, {"sha": "a", "sequence_index": 0}],
            "documents": [
                {"document_id": f"commit:{sha}", "content": f"feat: {sha}",
                 "author": "dev", "date": "2026-01-01T00:00:00Z"} for sha in ("a", "b")
            ],
            "pull_requests": [{"number": 1, "title": "feature", "body": "details", "merged_at": None}],
            "issues": [{"number": 2, "title": "issue", "created_at": "2026-01-01T00:00:00Z"}],
        }

    monkeypatch.setattr(github, "collect_repository", collect)
    history = asyncio.run(github.fetch_history(github.Repo("owner", "repo", "fixed", True), "request-token"))
    assert [c.sha for c in history.commits] == ["a", "b"]
    assert history.commits[0].message == "feat: a"
    assert history.commits[0].files == []
    assert history.pull_requests[0].number == 1
    assert history.issues[0].number == 2
    assert not folders[0].exists()


def test_collection_failure_propagates_and_removes_temp_files(monkeypatch):
    folders = []

    def collect(url, folder, **options):
        folders.append(folder)
        (folder / "partial.json").write_text("partial", encoding="utf-8")
        assert options["token"] == "server-token"
        assert not options["allow_private"]
        raise ValueError("incomplete collection")

    monkeypatch.setattr(github, "collect_repository", collect)
    monkeypatch.setattr(github.settings, "github_token", "server-token")
    with pytest.raises(ValueError, match="incomplete"):
        asyncio.run(github.fetch_history(github.Repo("owner", "repo", "fixed", False), None))
    assert not folders[0].exists()
