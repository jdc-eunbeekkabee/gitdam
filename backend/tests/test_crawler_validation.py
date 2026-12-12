from copy import deepcopy

import pytest

from app.crawler.refresh_metadata import write_bundle
from app.crawler.validate import REQUIRED_ITEMS, validate_bundle, validate_payload


@pytest.fixture
def payload():
    scope = {"repository_id": "team/repo", "snapshot_sha": "root"}
    return {
        "schema_version": "1.1", "repository": {"owner": "Team", "name": "Repo"},
        "collection": {"snapshot_sha": "root", "items": {k: {"status": "complete", "count": 0} for k in REQUIRED_ITEMS}},
        "statistics": {"total_commits": 1}, "contributors": [], "pull_requests": [], "issues": [],
        "commits": [{**scope, "sha": "root", "parent_shas": [], "sequence_index": 0}],
        "events": [{**scope, "event_id": "E1", "sequence_index": 0, "commit_shas": ["root"],
                    "parent_shas_by_commit": {"root": []}, "commit_order_indices": [0],
                    "source_urls": ["https://github.com/Team/Repo/commit/root"]}],
        "documents": [{**scope, "document_id": "commit:root", "type": "commit", "commit_sha": "root",
                       "parent_shas": [], "sequence_index": 0, "event_ids": ["E1"], "pr_numbers": [],
                       "issue_numbers": [], "content": "A" * 4100,
                       "source_url": "https://github.com/Team/Repo/commit/root"}],
    }


def test_valid_bundle_and_missing_chunk(payload, tmp_path):
    write_bundle(payload, tmp_path)
    result = validate_bundle(tmp_path)
    assert result["valid"] and result["ready_for_llm"]
    assert result["counts"]["rag_chunks"] == 3
    assert len(result["file_sha256"]) == 5
    path = tmp_path / "documents.jsonl"
    rows = path.read_text(encoding="utf-8").splitlines()
    path.write_text(rows[0] + "\n" + rows[2] + "\n", encoding="utf-8")
    broken = validate_bundle(tmp_path)
    assert not broken["valid"]
    assert "chunk_content_gap" in broken["errors"]
    assert broken["file_sha256"] != result["file_sha256"]


@pytest.mark.parametrize("mutation,expected", [
    (lambda p: p["events"].append(deepcopy(p["events"][0])), "duplicate_primary_event_membership"),
    (lambda p: p["documents"][0].update(repository_id="other/repo"), "scope_mismatch"),
    (lambda p: p["documents"][0].update(event_ids=["missing"]), "unknown_document_event"),
    (lambda p: p["commits"][0].update(parent_shas=["root"]), "invalid_parent_order"),
    (lambda p: p["documents"].clear(), "commit_document_coverage_mismatch"),
    (lambda p: p["events"][0].update(related_prs=[123]), "unknown_event_pr"),
    (lambda p: p["documents"][0].update(source_url="https://github.com/other/repo/commit/root"), "commit_source_mismatch"),
])
def test_broken_provenance_blocks_input(payload, mutation, expected):
    mutation(payload)
    result = validate_payload(payload)
    assert not result["ready_for_llm"] and expected in result["errors"]


def test_empty_pr_is_ready_but_failed_pr_is_not(payload):
    assert validate_payload(payload)["ready_for_llm"]
    payload["collection"]["items"]["pull_requests"]["status"] = "failed"
    result = validate_payload(payload)
    assert result["valid"] and not result["ready_for_llm"]


def test_outdated_context_is_rejected(payload, tmp_path):
    import json

    write_bundle(payload, tmp_path)
    context = tmp_path / "llm_context.json"
    data = json.loads(context.read_text(encoding="utf-8"))
    data["collection"]["snapshot_sha"] = "older"
    context.write_text(json.dumps(data), encoding="utf-8")
    assert "context_file_mismatch" in validate_bundle(tmp_path)["errors"]
