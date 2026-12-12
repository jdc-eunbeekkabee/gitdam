import base64
from copy import deepcopy

import httpx

from app.crawler.context import refresh_context
from app.crawler.rest import Collector


def report():
    return {"repository": {"owner": "a", "name": "b", "url": "https://github.com/a/b",
                           "readme": "old", "description": "old", "languages": {"Old": 10}},
            "contributors": [{"username": "dev", "commit_count": 17}],
            "documents": [{"document_id": "repository:readme", "type": "readme", "content": "old"},
                          {"document_id": "repository:metadata", "type": "repository", "content": "old"}]}


def test_refresh_context_preserves_scope_and_masks_text():
    def handler(request):
        path = request.url.path
        if path.endswith("/readme"):
            assert request.url.params["ref"] == "fixed-sha"
            return httpx.Response(200, json={"encoding": "base64", "content": base64.b64encode(
                b"hello person@example.com token=secret-value").decode(), "html_url": "https://github.com/a/b/readme"})
        if path.endswith("/languages"):
            return httpx.Response(200, json={"Python": 123})
        if path.endswith("/contributors"):
            return httpx.Response(200, json=[{"login": "dev", "id": 1, "contributions": 999, "type": "User"}])
        return httpx.Response(200, json={"description": "new", "created_at": "2026-01-01T00:00:00Z", "default_branch": "main"})
    data = report()
    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)) as client:
        collector = Collector(client)
        refresh_context(data, collector, "/repos/a/b", "fixed-sha")
    assert all(s["status"] == "complete" for s in collector.statuses.values())
    assert data["repository"]["languages"] == {"Python": 123}
    assert "person@example.com" not in data["repository"]["readme"]
    assert "secret-value" not in data["repository"]["readme"]
    assert data["contributors"][0]["commit_count"] == 17
    assert data["repository_contributors"][0]["commit_count"] == 999


def test_failed_refresh_keeps_previous_payload():
    data = report()
    previous = deepcopy(data)
    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(
        lambda r: httpx.Response(403),
    )) as client:
        collector = Collector(client)
        refresh_context(data, collector, "/repos/a/b", "sha")
    assert data["repository"] == previous["repository"]
    assert all(s["status"] == "failed" and s["payload_retained"] for s in collector.statuses.values())


def test_missing_readme_is_complete_empty():
    def handler(request):
        if request.url.path.endswith("/readme"):
            return httpx.Response(404)
        if request.url.path.endswith("/contributors"):
            return httpx.Response(200, json=[])
        return httpx.Response(200, json={})
    data = report()
    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)) as client:
        collector = Collector(client)
        refresh_context(data, collector, "/repos/a/b", "sha")
    assert collector.statuses["readme"]["status"] == "complete"
    assert collector.statuses["readme"]["count"] == 0
    assert data["repository"]["readme"] == ""
