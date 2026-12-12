import base64
import json

import httpx
import pytest

from app.crawler.collect import collect_repository, repo_from_url
from app.crawler.validate import validate_bundle


@pytest.mark.parametrize("url", ["https://github.com/a/b.git", "https://github.com/a/b/"])
def test_repository_url(url):
    assert repo_from_url(url) == "a/b"


@pytest.mark.parametrize("url", ["https://github.com.evil/a/b", "https://x@github.com/a/b", "https://github.com/a/b/tree/main", "https://github.com/a/b?x=1"])
def test_invalid_url(url):
    with pytest.raises(ValueError):
        repo_from_url(url)


@pytest.mark.parametrize("pinned,is_private", [(False, False), (True, False), (True, True)])
def test_new_url_to_validated_bundle(tmp_path, monkeypatch, pinned, is_private):
    import app.crawler.collect as module

    def commit(n):
        return {"sha": f"s{n}", "parents": [{"sha": f"s{n-1}"}] if n > 1 else [],
                "html_url": f"https://github.com/a/b/commit/s{n}", "author": {"login": "dev", "id": 1},
                "commit": {"message": "feat: work #2", "author": {"name": "dev"},
                           "committer": {"date": f"2026-01-0{n}T00:00:00Z"}}}

    def handler(request):
        if pinned:
            assert request.headers["Authorization"] == "Bearer request-token"
        path = request.url.path
        if path.endswith("/branches/main"):
            assert not pinned, "고정 SHA가 있으면 최신 HEAD를 다시 조회하지 않는다"
            data = {"commit": {"sha": "s3"}}
        elif path.endswith("/pulls/1/commits"):
            data = [{"sha": "s2"}]
        elif path.endswith("/commits"):
            assert request.url.params["sha"] == "s3"
            data = [commit(n) for n in (3, 2, 1)]
        elif path.endswith("/pulls"):
            data = [{"number": 1, "head": {"ref": "feat/work"}, "title": "Work #2", "body": "token=hidden",
                     "user": {"login": "dev"}, "state": "closed", "merged_at": "2026-01-03T00:00:00Z",
                     "merge_commit_sha": "s3", "html_url": "https://github.com/a/b/pull/1"}]
        elif path.endswith("/issues"):
            data = [{"number": 2, "title": "Request", "state": "closed", "html_url": "https://github.com/a/b/issues/2"},
                    {"number": 1, "pull_request": {}}]
        elif path.endswith("/readme"):
            assert request.url.params["ref"] == "s3"
            data = {"encoding": "base64", "content": base64.b64encode(b"project").decode(), "html_url": "https://github.com/a/b/README.md"}
        elif path.endswith("/languages"):
            data = {"Python": 10}
        elif path.endswith("/contributors"):
            data = [{"login": "dev", "id": 1, "type": "User", "contributions": 3}]
        else:
            data = {"private": is_private, "default_branch": "main", "description": "project", "created_at": "2026-01-01T00:00:00Z"}
        return httpx.Response(200, json=data)

    original = httpx.Client
    monkeypatch.setattr(module.httpx, "Client", lambda **kwargs: original(**kwargs, transport=httpx.MockTransport(handler)))
    monkeypatch.setattr(module, "settings", lambda: {"GITHUB_TOKEN": "server-token"} if pinned else {})
    options = {"snapshot_sha": "s3", "token": "request-token", "allow_private": is_private} if pinned else {}
    report = collect_repository("https://github.com/a/b", tmp_path, **options)
    assert report["statistics"]["total_commits"] == 3
    assert report["statistics"]["total_issues"] == 1
    assert all("hidden" not in d["content"] for d in report["documents"])
    assert [c["sha"] for c in report["commits"]] == ["s1", "s2", "s3"]
    assert validate_bundle(tmp_path)["ready_for_llm"]
    assert json.loads((tmp_path / "manifest.json").read_text(encoding="utf-8"))["total_commits"] == 3
