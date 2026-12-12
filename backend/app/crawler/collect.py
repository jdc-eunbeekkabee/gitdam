"""새 공개 GitHub URL에서 기본 브랜치 전체 기록을 수집한다."""

import argparse
import os
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

import httpx
from dotenv import dotenv_values

from app.crawler.context import clean, refresh_context
from app.crawler.metadata import enrich_payload, order_commits
from app.crawler.refresh_metadata import write_bundle, write_json
from app.crawler.rest import Collector
from app.crawler.validate import validate_bundle, validate_payload


def repo_from_url(url):
    parsed = urlsplit(url.strip())
    path = parsed.path.rstrip("/").removesuffix(".git")
    if parsed.scheme != "https" or parsed.netloc.lower() != "github.com" or parsed.query or parsed.fragment:
        raise ValueError("https://github.com/owner/repo 형식이 필요합니다")
    if not re.fullmatch(r"/[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", path) or path.split("/")[-1] in (".", ".."):
        raise ValueError("저장소 루트 URL이 필요합니다")
    return path.lstrip("/")


def settings():
    root = Path(__file__).resolve().parents[3]
    result = {}
    for path in (root / ".env", root / "backend/.env"):
        if path.exists():
            result.update({k: v for k, v in dotenv_values(path, interpolate=False).items() if v})
    result.update(os.environ)
    return result


def classify(message):
    title = message.split("\n", 1)[0].lower()
    for label, pattern in (
        ("REVERT", r"\brevert\b|되돌"), ("BUG_FIX", r"\bfix\b|\bbug\b|오류|버그"),
        ("FEATURE", r"\bfeat\b|\badd\b|구현|추가"), ("PERFORMANCE", r"\bperf\b|최적화"),
        ("REFACTOR", r"\brefactor\b|리팩"), ("DOCUMENT", r"\bdocs?\b|readme|문서"),
        ("TEST", r"\btest\b|테스트"), ("MERGE", r"^merge"), ("CONFIG", r"\bchore\b|설정"),
        ("INIT", r"initial|first commit|초기"),
    ):
        if re.search(pattern, title):
            return label
    return "UNKNOWN"


def build_report(repo, snapshot, branch, raw_commits, pulls, issues, associations, statuses, collected_at):
    ordered, missing = order_commits(raw_commits)
    if missing:
        raise ValueError("전체 커밋에 부모 누락이 있습니다")
    commits = {c["sha"]: c for c in ordered}
    issue_numbers = {i["number"] for i in issues}
    groups = defaultdict(list)
    previous_fallback = None
    fallback_index = 0
    for commit in ordered:
        sha = commit["sha"]
        prs = sorted(associations.get(sha, []))
        references = set(int(n) for n in re.findall(r"(?<![\w/])#(\d+)\b", commit["commit"]["message"])) & issue_numbers
        if prs:
            key = ("pr", prs[0])
        elif references:
            key = ("issue_reference", min(references))
        else:
            # 파일 Diff 미수집이므로 변경 경로를 추정하지 않는다. 인접 시각·유형만 사용한다.
            kind = classify(commit["commit"]["message"])
            date = datetime.fromisoformat(commit["commit"]["committer"]["date"].replace("Z", "+00:00"))
            if previous_fallback is None or previous_fallback[0] != kind or abs((date - previous_fallback[1]).total_seconds()) > 86400 or len(groups[("heuristic", fallback_index)]) >= 12:
                fallback_index += 1
            key = ("heuristic", fallback_index)
            previous_fallback = (kind, date)
        groups[key].append(commit)
    events, documents = [], []
    people = {}
    for group_index, (key, rows) in enumerate(groups.items(), 1):
        event_id = f"E{group_index:04d}"
        shas = [c["sha"] for c in rows]
        related_prs = sorted({p for sha in shas for p in associations.get(sha, [])})
        related_issues = set()
        for c in rows:
            related_issues.update(int(n) for n in re.findall(r"(?<![\w/])#(\d+)\b", c["commit"]["message"]))
        for p in pulls:
            if p["number"] in related_prs:
                related_issues.update(int(n) for n in re.findall(r"(?<![\w/])#(\d+)\b", p["title"] + "\n" + p["body"]))
        dates = [c["commit"]["committer"]["date"] for c in rows]
        messages = [clean(c["commit"]["message"], 20000) for c in rows]
        authors = []
        for c, message in zip(rows, messages):
            user = c.get("author") or {}
            identity = user.get("login") or f"unlinked:{c['sha']}"
            authors.append(identity)
            person = people.setdefault(identity, {"identity": identity, "username": user.get("login"),
                "display_name": clean(c["commit"]["author"].get("name"), 200), "id": user.get("id"),
                "avatar_url": user.get("avatar_url"), "is_bot": user.get("type") == "Bot", "commit_count": 0,
                "feature_count": 0, "fix_count": 0, "refactor_count": 0, "pr_count": 0, "review_count": None,
                "main_files": [], "first_commit": c["commit"]["committer"]["date"], "last_commit": c["commit"]["committer"]["date"]})
            person["commit_count"] += 1
            person["first_commit"] = min(person["first_commit"], c["commit"]["committer"]["date"])
            person["last_commit"] = max(person["last_commit"], c["commit"]["committer"]["date"])
            for field, value in (("feature_count", "FEATURE"), ("fix_count", "BUG_FIX"), ("refactor_count", "REFACTOR")):
                person[field] += int(classify(message) == value)
            documents.append({"document_id": f"commit:{c['sha']}", "type": "commit", "event_id": event_id,
                              "content": message or "[empty commit message]", "source_url": c["html_url"],
                              "author": identity, "date": c["commit"]["committer"]["date"]})
        primary = next((p for p in pulls if key == ("pr", p["number"])), None)
        events.append({"event_id": event_id, "title": primary["title"] if primary else messages[0].split("\n")[0],
                       "type": Counter(classify(m) for m in messages).most_common(1)[0][0], "date": min(dates), "end_date": max(dates),
                       "authors": sorted(set(authors)), "commit_shas": shas, "commit_messages": messages, "changed_files": [],
                       "related_prs": related_prs, "related_issues": sorted(related_issues & issue_numbers),
                       "source_urls": [c["html_url"] for c in rows], "grouping_basis": key[0], "is_inferred": key[0] != "pr"})
    for name, rows in (("pull_request", pulls), ("issue", issues)):
        for row in rows:
            if name == "pull_request" and row["author"] in people:
                people[row["author"]]["pr_count"] += 1
            documents.append({"document_id": f"{name}:{row['number']}", "type": name, "content": row["title"] + "\n" + row["body"],
                              "source_url": row["url"]})
    owner, name = repo.split("/")
    report = {"repository": {"owner": owner, "name": name, "url": f"https://github.com/{repo}", "default_branch": branch},
              "collection": {"snapshot_sha": snapshot, "scope": "default_branch", "collected_at": collected_at,
                             "text_is_truncated": any(len(c["commit"]["message"]) > 20000 for c in ordered),
                             "warnings": ["Diff 미수집: 변경 파일·영역은 추정하지 않음", "PR·이슈는 저장소 전체 조회 시점 자료", "영문 키워드 분류와 휴리스틱 사건은 의미 검토 필요"]},
              "statistics": {"total_commits": len(commits), "total_prs": len(pulls), "total_issues": len(issues),
                             "total_contributors": sum(bool(p["username"]) for p in people.values()),
                             "total_author_identities": len(people),
                             "unlinked_author_commit_count": sum(p["commit_count"] for p in people.values() if not p["username"])},
              "contributors": list(people.values()),
              "events": events, "documents": documents, "pull_requests": pulls, "issues": issues}
    return report


def collect_repository(url: str, folder: Path, *, token: str | None = None,
                       snapshot_sha: str | None = None, allow_private: bool = False):
    repo = repo_from_url(url)
    config = settings()
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "gitdam-crawler"}
    if token is None:
        token = config.get("GITHUB_TOKEN") or config.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    base = f"/repos/{repo}"
    checked_at = datetime.now(timezone.utc).isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    with httpx.Client(base_url="https://api.github.com", headers=headers, timeout=60) as client:
        collector = Collector(client)
        meta = collector.collect("repository", base)
        if not meta or (meta.get("private") and not (allow_private and token)):
            raise ValueError("저장소 정보를 읽을 수 없거나 비공개 저장소 접근이 허용되지 않았습니다")
        branch = meta["default_branch"]
        if snapshot_sha:
            snapshot = snapshot_sha
        else:
            head = collector.collect("branch_head", base + f"/branches/{branch}")
            if not head:
                raise ValueError("기본 브랜치 HEAD를 확인할 수 없습니다")
            snapshot = head["commit"]["sha"]
        commits = collector.collect("commits", base + "/commits", many=True, params={"sha": snapshot})
        raw_pulls = collector.collect("pull_requests", base + "/pulls", many=True, params={"state": "all"})
        raw_issues = collector.collect("issues", base + "/issues", many=True, params={"state": "all"})
        print(f"REST lists: {len(commits)} commits, {len(raw_pulls)} PRs", flush=True)
        associations = defaultdict(set)
        normalized = {}
        for name, rows in (("pull_requests", raw_pulls), ("issues", raw_issues)):
            normalized[name] = []
            for row in {r["number"]: r for r in rows}.values():
                if name == "issues" and "pull_request" in row:
                    continue
                normalized[name].append({"number": row["number"], "title": clean(row.get("title"), 1000),
                    "body": clean(row.get("body"), 20000), "author": (row.get("user") or {}).get("login"),
                    "state": row["state"], "merged_at": row.get("merged_at"), "created_at": row.get("created_at"),
                    "closed_at": row.get("closed_at"), "url": row["html_url"],
                    "labels": [clean(l["name"], 200) for l in row.get("labels", [])]})
        collector.statuses["issues"]["count"] = len(normalized["issues"])
        # dev→main 같은 통합 PR은 개별 기능 PR을 덮으므로 그룹화 근거에서 제외한다.
        association_complete = True
        incomplete_prs = []
        integration = []
        for index, pull in enumerate(raw_pulls, 1):
            if pull["head"]["ref"] in ("dev", "main", "develop", "master"):
                integration.append(pull["number"])
                continue
            key = f"pr_commits:{pull['number']}"
            rows = collector.collect(key, base + f"/pulls/{pull['number']}/commits", many=True)
            if collector.statuses[key]["status"] != "complete" or len(rows) >= 250:
                association_complete = False
                incomplete_prs.append({"number": pull["number"], "reason": "query_failed_or_partial"
                    if collector.statuses[key]["status"] != "complete" else "github_250_commit_limit"})
            for commit in rows:
                associations[commit["sha"]].add(pull["number"])
            if pull.get("merged_at") and pull.get("merge_commit_sha"):
                associations[pull["merge_commit_sha"]].add(pull["number"])
            if index % 25 == 0:
                print(f"PR associations: {index}/{len(raw_pulls)}", flush=True)
        statuses = {key: value for key, value in collector.statuses.items() if not key.startswith("pr_commits:")}
        statuses["pr_commit_links"] = {"status": "complete" if association_complete else "partial",
            "count": len(associations), "excluded_integration_pr_numbers": integration,
            "scope": "feature_pr_membership", "incomplete_prs": incomplete_prs,
            "reason": "one_or_more_pr_queries_incomplete" if incomplete_prs else "integration_prs_preserved_as_documents"}
        report = build_report(repo, snapshot, branch, commits, normalized["pull_requests"], normalized["issues"], associations, statuses, checked_at)
        refresh_context(report, collector, base, snapshot)
        statuses.update({k: v for k, v in collector.statuses.items() if k in ("repository", "readme", "languages", "contributors")})
        for name in ("commit_diffs", "directory_tree", "code_reviews", "releases", "actions", "branches"):
            statuses[name] = {"status": "not_collected", "count": 0}
        for status in statuses.values():
            status["checked_at"] = checked_at
        report["collection"]["metadata_verified_at"] = checked_at
        report = enrich_payload(report, commits, statuses)
        report["collection"]["text_is_truncated"] |= any(len(r.get("body") or "") > 20000 for r in raw_pulls + raw_issues)
        check = validate_payload(report)
        if not check["ready_for_llm"]:
            write_json(folder / "collection-check.json", {"validation": check, "items": statuses})
            raise ValueError("수집 또는 전처리 검증 미완료. collection-check.json을 확인하세요")
        write_bundle(report, folder)
        manifest_path = folder / "manifest.json"
        import json
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest.update(repository=report["repository"]["url"], collected_at=checked_at,
                        chunk_size_chars=2000, overlap_chars=100,
                        files=["analysis.json", "llm_context.json", "events.jsonl", "documents.jsonl"])
        write_json(manifest_path, manifest)
        validation = validate_bundle(folder)
        write_json(folder / "validation.json", validation)
        if not validation["ready_for_llm"]:
            raise ValueError("전달 파일 검증 실패")
        print(f"Validated: {len(commits)} commits, {len(report['events'])} events", flush=True)
        return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    collect_repository(args.url, args.output)


if __name__ == "__main__":
    main()
