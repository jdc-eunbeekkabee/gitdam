import json
from pathlib import Path

import pytest

from app.crawler.handoff import HandoffDataset

SAMPLE = Path(__file__).resolve().parents[1] / "data/crawler/pesc-mate"


@pytest.fixture
def dataset():
    manifest = json.loads((SAMPLE / "manifest.json").read_text(encoding="utf-8"))
    return HandoffDataset(SAMPLE, repository_id=manifest["repository_id"], snapshot_sha=manifest["snapshot_sha"])


def test_full_timeline_and_exact_evidence(dataset):
    indices = dataset.event_index()
    assert len(indices) == len(dataset.report["events"])
    assert [e["sequence_index"] for e in indices] == list(range(len(indices)))
    covered = set()
    for row in indices:
        item = dataset.event_input(row["event_id"], max_evidence_chars=1000000)
        assert not item["requires_summarization"]
        docs = item["evidence_documents"]
        assert {d["commit_sha"] for d in docs if d["type"] == "commit"} == set(item["event"]["commit_shas"])
        assert all(d["repository_id"] == dataset.repository_id and d["snapshot_sha"] == dataset.snapshot_sha for d in docs)
        covered.update(item["event"]["commit_shas"])
    assert len(covered) == dataset.report["statistics"]["total_commits"]


def test_budget_excess_keeps_all_references(dataset):
    event_id = dataset.event_index()[0]["event_id"]
    item = dataset.event_input(event_id, max_evidence_chars=0)
    assert item["requires_summarization"] and not item["evidence_documents"]
    assert item["omitted_document_ids"] == item["evidence_document_ids"]
    assert len(dataset.documents(item["omitted_document_ids"])) == len(item["omitted_document_ids"])
    assert item["evidence_budget"]["used"] == 0


def test_other_scope_rejected(dataset):
    with pytest.raises(ValueError, match="일치"):
        HandoffDataset(SAMPLE, repository_id="other/project", snapshot_sha=dataset.snapshot_sha)
    with pytest.raises(ValueError, match="일치"):
        HandoffDataset(SAMPLE, repository_id=dataset.repository_id, snapshot_sha="old-snapshot")
    with pytest.raises(ValueError):
        dataset.event_input("unknown-event")
    with pytest.raises(ValueError):
        dataset.documents(["unknown-document"])


def test_returned_values_do_not_mutate_shared_context(dataset):
    context = dataset.context()
    context["repository"]["name"] = "changed"
    assert dataset.context()["repository"]["name"] != "changed"
    event_id = dataset.event_index()[0]["event_id"]
    item = dataset.event_input(event_id)
    item["event"]["commit_shas"].clear()
    assert dataset.event_input(event_id)["event"]["commit_shas"]
