"""LLM 전달 전 구조·근거 연결 검증. 사건의 의미나 사실 해석은 검증하지 않는다."""

import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

REQUIRED_ITEMS = ("repository", "readme", "contributors", "languages", "commits", "pull_requests", "issues")


def validate_payload(report):
    errors = []
    warnings = []
    counts = {}

    def require(condition, code):
        if not condition:
            errors.append(code)

    try:
        repo = report["repository"]
        repo_id = f"{repo['owner']}/{repo['name']}".lower()
        snapshot = report["collection"]["snapshot_sha"]
        commits, events, documents = report["commits"], report["events"], report["documents"]
        counts.update(commits=len(commits), events=len(events), documents=len(documents))
        by_sha = {c["sha"]: c for c in commits}
        by_event = {e["event_id"]: e for e in events}
        require(len(by_sha) == len(commits), "duplicate_commit_sha")
        require(len(by_event) == len(events), "duplicate_event_id")
        require(snapshot in by_sha, "snapshot_not_in_commits")
        reachable = set()
        pending = [snapshot]
        while pending:
            sha = pending.pop()
            if sha in reachable or sha not in by_sha:
                continue
            reachable.add(sha)
            pending.extend(by_sha[sha]["parent_shas"])
        require(reachable == set(by_sha), "commits_not_reachable_from_snapshot")
        require(sorted(c["sequence_index"] for c in commits) == list(range(len(commits))), "invalid_commit_sequence")
        memberships = Counter(sha for e in events for sha in e["commit_shas"])
        require(set(memberships) == set(by_sha), "event_commit_coverage_mismatch")
        require(all(n == 1 for n in memberships.values()), "duplicate_primary_event_membership")
        prs = {p["number"] for p in report.get("pull_requests", [])}
        issues = {i["number"] for i in report.get("issues", [])}
        document_ids = [d["document_id"] for d in documents]
        require(len(set(document_ids)) == len(document_ids), "duplicate_document_id")
        for record in commits + events + documents:
            require(record.get("repository_id") == repo_id and record.get("snapshot_sha") == snapshot, "scope_mismatch")
        for commit in commits:
            for parent in commit["parent_shas"]:
                require(parent in by_sha, "missing_parent")
                if parent in by_sha:
                    require(by_sha[parent]["sequence_index"] < commit["sequence_index"], "invalid_parent_order")
        require(sorted(e["sequence_index"] for e in events) == list(range(len(events))), "invalid_event_sequence")
        for event in events:
            require(bool(event["commit_shas"]), "empty_event")
            require(set(event.get("related_prs", [])) <= prs, "unknown_event_pr")
            require(set(event.get("related_issues", [])) <= issues, "unknown_event_issue")
            require(bool(event.get("source_urls")), "missing_event_source")
            for index, sha in enumerate(event["commit_shas"]):
                if sha in by_sha:
                    require(event["parent_shas_by_commit"].get(sha) == by_sha[sha]["parent_shas"], "event_parent_mismatch")
                    require(event["commit_order_indices"][index] == by_sha[sha]["sequence_index"], "event_commit_order_mismatch")
        documented = set()
        def commit_source_matches(url, sha):
            parsed = urlsplit(url)
            return parsed.scheme == "https" and parsed.netloc.lower() == "github.com" and parsed.path.lower().rstrip("/") == f"/{repo_id}/commit/{sha}".lower()

        for doc in documents:
            require(bool(doc.get("source_url")), "missing_document_source")
            require(isinstance(doc["content"], str), "invalid_document_content")
            require(set(doc["event_ids"]) <= by_event.keys(), "unknown_document_event")
            require(set(doc["pr_numbers"]) <= prs, "unknown_document_pr")
            require(set(doc["issue_numbers"]) <= issues, "unknown_document_issue")
            if doc["type"] == "commit":
                sha = doc["commit_sha"]
                documented.add(sha)
                require(commit_source_matches(doc.get("source_url", ""), sha), "commit_source_mismatch")
                require(sha in by_sha, "unknown_document_commit")
                if sha in by_sha:
                    require(doc["parent_shas"] == by_sha[sha]["parent_shas"], "document_parent_mismatch")
                    require(doc["sequence_index"] == by_sha[sha]["sequence_index"], "document_order_mismatch")
                    require(bool(doc["event_ids"]) and all(sha in by_event[e]["commit_shas"] for e in doc["event_ids"] if e in by_event), "document_event_commit_mismatch")
        require(documented == set(by_sha), "commit_document_coverage_mismatch")
        require(report["statistics"]["total_commits"] == len(commits), "statistics_commit_count_mismatch")
        incomplete = [name for name in REQUIRED_ITEMS if report["collection"].get("items", {}).get(name, {}).get("status") != "complete"]
        if incomplete:
            warnings.append({"code": "p0_collection_incomplete", "items": incomplete})
        if report["collection"].get("text_is_truncated"):
            warnings.append({"code": "text_truncated"})
        inferred = sum(bool(e.get("is_inferred")) for e in events)
        if inferred:
            warnings.append({"code": "inferred_events_need_semantic_review", "count": inferred})
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        errors.append("invalid_or_missing_required_fields")
        incomplete = list(REQUIRED_ITEMS)
    return {"valid": not errors, "ready_for_llm": not errors and not incomplete,
            "counts": counts, "errors": sorted(set(errors)), "warnings": warnings,
            "scope": "structure_and_provenance_only"}


def validate_bundle(folder: Path):
    hashes = {}
    try:
        names = ("analysis.json", "llm_context.json", "events.jsonl", "documents.jsonl", "manifest.json")
        raw = {name: (folder / name).read_bytes() for name in names}
        hashes = {name: hashlib.sha256(data).hexdigest() for name, data in raw.items()}
        report = json.loads(raw["analysis.json"])
        result = validate_payload(report)
        context = json.loads(raw["llm_context.json"])
        manifest = json.loads(raw["manifest.json"])
        events = [json.loads(line) for line in raw["events.jsonl"].decode("utf-8").splitlines() if line.strip()]
        chunks = [json.loads(line) for line in raw["documents.jsonl"].decode("utf-8").splitlines() if line.strip()]

        def check(condition, code):
            if not condition:
                result["errors"].append(code)

        check(events == report["events"], "events_file_mismatch")
        for key in ("schema_version", "repository", "collection", "statistics", "contributors"):
            check(context[key] == report[key], "context_file_mismatch")
        check(manifest["snapshot_sha"] == report["collection"]["snapshot_sha"], "manifest_snapshot_mismatch")
        for key, actual in (("total_commits", len(report["commits"])), ("event_count", len(events)),
                            ("document_count", len(report["documents"])), ("rag_chunk_count", len(chunks))):
            check(manifest[key] == actual, "manifest_count_mismatch")
        check(len({c["document_id"] for c in chunks}) == len(chunks), "duplicate_chunk_id")
        by_doc = {d["document_id"]: d for d in report["documents"]}
        grouped = {}
        for chunk in chunks:
            parent = by_doc.get(chunk["parent_document_id"])
            check(parent is not None, "unknown_chunk_parent")
            if parent is None:
                continue
            grouped.setdefault(parent["document_id"], []).append(chunk)
            check(all(chunk.get(k) == v for k, v in parent.items() if k not in ("document_id", "content")), "chunk_metadata_mismatch")
            start, end = chunk["char_start"], chunk["char_end"]
            check(0 <= start < end <= len(parent["content"]) and end - start <= 2000, "invalid_chunk_bounds")
            check(chunk["content"] == parent["content"][start:end], "chunk_content_mismatch")
        check(set(grouped) == {d["document_id"] for d in report["documents"] if d["content"].strip()}, "chunk_document_coverage_mismatch")
        for doc_id, rows in grouped.items():
            rows.sort(key=lambda c: c["char_start"])
            check(rows[0]["char_start"] == 0 and rows[-1]["char_end"] == len(by_doc[doc_id]["content"]), "chunk_edge_gap")
            check(all(a["char_end"] >= b["char_start"] for a, b in zip(rows, rows[1:])), "chunk_content_gap")
        result["counts"]["rag_chunks"] = len(chunks)
        result["errors"] = sorted(set(result["errors"]))
        result["valid"] = not result["errors"]
        result["ready_for_llm"] = result["ready_for_llm"] and result["valid"]
    except (OSError, ValueError, KeyError, TypeError, IndexError, AttributeError):
        result = {"valid": False, "ready_for_llm": False, "errors": ["invalid_bundle_files"], "warnings": []}
    result.update(checked_at=datetime.now(timezone.utc).isoformat(), file_sha256=hashes)
    return result


def main():
    parser = argparse.ArgumentParser(description="LLM 전달 데이터의 구조와 근거 연결 검사")
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    result = validate_bundle(args.folder)
    output = args.folder / "validation.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({key: result[key] for key in ("valid", "ready_for_llm", "errors")}, ensure_ascii=True))
    return 0 if result["ready_for_llm"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
