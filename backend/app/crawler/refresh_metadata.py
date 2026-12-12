"""기존 전달 데이터에 기준 SHA의 REST 부모 관계와 수집 상태를 보강한다."""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx
from dotenv import dotenv_values

from app.crawler.metadata import enrich_payload
from app.crawler.rest import Collector
from app.crawler.context import refresh_context
from app.crawler.validate import validate_bundle, validate_payload


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def write_bundle(report: dict, folder: Path):
    write_json(folder / "analysis.json", report)
    context_path = folder / "llm_context.json"
    context = json.loads(context_path.read_text(encoding="utf-8")) if context_path.exists() else {}
    context.update({key: report[key] for key in ("schema_version", "repository", "collection", "statistics", "contributors")})
    write_json(context_path, context)
    with (folder / "events.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for event in report["events"]:
            stream.write(json.dumps(event, ensure_ascii=False) + "\n")
    chunks = 0
    with (folder / "documents.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
        for doc in report["documents"]:
            text = doc["content"]
            if not text.strip():
                continue
            start = 0
            index = 0
            while start < len(text):
                end = min(start + 2000, len(text))
                chunk = {**doc, "document_id": f"{doc['document_id']}:chunk-{index:03d}",
                         "parent_document_id": doc["document_id"], "content": text[start:end],
                         "char_start": start, "char_end": end}
                stream.write(json.dumps(chunk, ensure_ascii=False) + "\n")
                chunks += 1
                if end == len(text):
                    break
                start = end - 100
                index += 1
    manifest_path = folder / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    manifest.update(schema_version="1.1", repository_id=report["events"][0]["repository_id"] if report["events"] else
                    f"{report['repository']['owner']}/{report['repository']['name']}".lower(),
                    snapshot_sha=report["collection"]["snapshot_sha"],
                    metadata_verified_at=report["collection"].get("metadata_verified_at"),
                    total_commits=len(report["commits"]), event_count=len(report["events"]),
                    document_count=len(report["documents"]), rag_chunk_count=chunks)
    write_json(manifest_path, manifest)


def refresh(folder: Path):
    report = json.loads((folder / "analysis.json").read_text(encoding="utf-8"))
    root = Path(__file__).resolve().parents[3]
    token = os.getenv("GITHUB_TOKEN") or os.getenv("GH_TOKEN")
    if not token:
        for path in (root / "backend/.env", root / ".env"):
            if path.exists():
                token = dotenv_values(path, interpolate=False).get("GITHUB_TOKEN")
                if token:
                    break
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "gitdam-crawler"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    repo = report["repository"]
    base = f"/repos/{repo['owner']}/{repo['name']}"
    checked_at = datetime.now(timezone.utc).isoformat()
    with httpx.Client(base_url="https://api.github.com", headers=headers, timeout=60) as client:
        collector = Collector(client)
        commits = collector.collect("commits", base + "/commits", many=True,
                                    params={"sha": report["collection"]["snapshot_sha"]})
        refresh_context(report, collector, base, report["collection"]["snapshot_sha"])
        statuses = {}
        # 빈 PR·이슈와 요청 실패를 명시적으로 구분하며, 기존 레코드 범위도 대조한다.
        for name, suffix in (("pull_requests", "/pulls"), ("issues", "/issues")):
            rows = collector.collect(name, base + suffix, many=True, params={"state": "all"})
            if name == "issues":
                rows = [r for r in rows if "pull_request" not in r]
                collector.statuses[name]["count"] = len(rows)
            if collector.statuses[name]["status"] == "complete":
                old = {r["number"] for r in report.get(name, [])}
                if old != {r["number"] for r in rows}:
                    collector.statuses[name].update(status="partial", reason="legacy_payload_record_set_changed")
        statuses.update(collector.statuses)
    for name in ("commit_diffs", "directory_tree", "code_reviews", "releases", "actions", "branches"):
        statuses[name] = {"status": "not_collected", "count": 0}
    for status in statuses.values():
        status["checked_at"] = checked_at
    if collector.statuses["commits"]["status"] != "complete":
        write_json(folder / "collection-check.json", {"items": statuses, "checked_at": checked_at})
        raise RuntimeError("커밋 수집 미완료. 기존 데이터는 유지하며 collection-check.json에 실패 상태를 저장했습니다")
    result = enrich_payload(report, commits, statuses)
    result["collection"]["metadata_verified_at"] = checked_at
    preflight = validate_payload(result)
    if not preflight["valid"]:
        write_json(folder / "collection-check.json", {"items": statuses, "validation": preflight})
        raise RuntimeError("원문 연결 검증 실패. 기존 전달 데이터는 유지합니다")
    write_bundle(result, folder)
    validation = validate_bundle(folder)
    write_json(folder / "validation.json", validation)
    if not validation["valid"]:
        raise RuntimeError("전달 데이터의 구조 또는 근거 연결 검증 실패: validation.json을 확인하세요")
    print(json.dumps({"commits": len(result["commits"]), "events": len(result["events"]),
                      "missing_parents": len(result["collection"]["missing_parent_shas"]), "items": statuses}, ensure_ascii=True))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    refresh(args.folder)
