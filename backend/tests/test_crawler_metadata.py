import httpx
import pytest

from app.crawler.metadata import enrich_payload, order_commits
from app.crawler.rest import Collector


def fixture_report():
    return {"repository": {"owner": "Team", "name": "Repo"},
            "collection": {"snapshot_sha": "child"},
            "events": [{"event_id": "E1", "commit_shas": ["child", "root"],
                        "commit_messages": ["child message", "root message"],
                        "related_prs": [3], "related_issues": [8]}],
            "documents": [{"document_id": "commit:child", "type": "commit", "event_id": "E1", "content": "x"},
                          {"document_id": "pull_request:3", "type": "pull_request", "content": "x"},
                          {"document_id": "repository:readme", "type": "readme", "content": "x"}]}


def test_metadata_and_topological_order():
    commits = [{"sha": "child", "parents": [{"sha": "root"}]}, {"sha": "root", "parents": []}]
    result = enrich_payload(fixture_report(), commits, {"commits": {"status": "complete", "count": 2}})
    assert [c["sha"] for c in result["commits"]] == ["root", "child"]
    event = result["events"][0]
    assert event["commit_messages"] == ["child message", "root message"]
    assert event["parent_shas_by_commit"] == {"child": ["root"], "root": []}
    for record in result["events"] + result["documents"]:
        assert record["repository_id"] == "team/repo" and record["snapshot_sha"] == "child"
    doc = result["documents"][0]
    assert doc["event_ids"] == ["E1"] and "event_id" not in doc
    assert doc["commit_sha"] == "child" and doc["parent_shas"] == ["root"]
    assert doc["pr_numbers"] == [3] and doc["issue_numbers"] == [8]
    assert doc["sequence_index"] == 1
    assert result["documents"][1]["event_ids"] == ["E1"]
    assert result["documents"][2]["event_ids"] == []


def test_missing_parent_is_partial():
    result = enrich_payload(fixture_report(), [{"sha": "root", "parents": [{"sha": "missing"}]},
                                              {"sha": "child", "parents": [{"sha": "root"}]}],
                            {"commits": {"status": "complete", "count": 2}})
    assert result["collection"]["items"]["commits"]["status"] == "partial"
    assert not result["collection"]["commits_complete"]


def test_mismatch_and_cycle():
    with pytest.raises(ValueError):
        enrich_payload(fixture_report(), [], {})
    with pytest.raises(ValueError, match="순환"):
        order_commits([{"sha": "self", "parents": [{"sha": "self"}]}])


@pytest.mark.parametrize("failure_at,expected,count", [(0, "failed", 0), (1, "partial", 1), (2, "complete", 2)])
def test_page_status(failure_at, expected, count):
    def handler(request):
        page = int(request.url.params.get("page", 0))
        if page == failure_at:
            return httpx.Response(403, json={"message": "forbidden"})
        headers = {"Link": '<https://api.github.com/list?page=1>; rel="next"'} if page == 0 else {}
        return httpx.Response(200, json=[{"number": page}], headers=headers)
    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(handler)) as client:
        collector = Collector(client)
        rows = collector.collect("pull_requests", "/list", many=True)
    assert len(rows) == count
    assert collector.statuses["pull_requests"]["status"] == expected


def test_no_pr_is_complete_zero():
    with httpx.Client(base_url="https://api.github.com", transport=httpx.MockTransport(
        lambda r: httpx.Response(200, json=[]),
    )) as client:
        collector = Collector(client)
        assert collector.collect("pull_requests", "/pulls", many=True) == []
        assert collector.statuses["pull_requests"] == {"status": "complete", "count": 0, "pages": 1}


def test_chunk_export_keeps_filter_metadata(tmp_path):
    import json
    from app.crawler.refresh_metadata import write_bundle

    report = fixture_report()
    report.update(statistics={"total_commits": 2}, contributors=[])
    report["documents"][0]["content"] = "가" * 4100
    report = enrich_payload(report, [{"sha": "root", "parents": []},
                                     {"sha": "child", "parents": [{"sha": "root"}]}],
                            {"commits": {"status": "complete", "count": 2}})
    write_bundle(report, tmp_path)
    rows = [json.loads(line) for line in (tmp_path / "documents.jsonl").read_text(encoding="utf-8").splitlines()]
    commit_chunks = [d for d in rows if d["type"] == "commit"]
    assert len(commit_chunks) == 3
    assert all(d["repository_id"] == "team/repo" and d["snapshot_sha"] == "child" and
               d["parent_shas"] == ["root"] and d["event_ids"] == ["E1"] for d in commit_chunks)
    assert commit_chunks[0]["content"] + "".join(d["content"][100:] for d in commit_chunks[1:]) == "가" * 4100
