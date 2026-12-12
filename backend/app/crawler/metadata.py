"""원래 사건 구성을 유지하면서 네 가지 P0 메타데이터를 보강한다."""

from collections import defaultdict
from copy import deepcopy
from heapq import heappop, heappush


def order_commits(commits: list[dict]) -> tuple[list[dict], list[str]]:
    unique = {c["sha"]: c for c in commits}
    positions = {sha: i for i, sha in enumerate(unique)}
    children = defaultdict(list)
    degrees = {}
    missing = set()
    for sha, commit in unique.items():
        parents = {p["sha"] for p in commit.get("parents", [])}
        missing.update(parents - unique.keys())
        degrees[sha] = len(parents & unique.keys())
        for parent in parents & unique.keys():
            children[parent].append(sha)
    queue = [(positions[sha], sha) for sha, n in degrees.items() if n == 0]
    from heapq import heapify

    heapify(queue)
    ordered = []
    while queue:
        _, sha = heappop(queue)
        ordered.append(unique[sha])
        for child in children[sha]:
            degrees[child] -= 1
            if degrees[child] == 0:
                heappush(queue, (positions[child], child))
    if len(ordered) != len(unique):
        raise ValueError("커밋 부모 관계에 순환이 있습니다")
    return ordered, sorted(missing)


def enrich_payload(report: dict, commits: list[dict], statuses: dict) -> dict:
    result = deepcopy(report)
    repository = result["repository"]
    repo_id = f"{repository['owner']}/{repository['name']}".lower()
    snapshot = result["collection"]["snapshot_sha"]
    ordered, missing = order_commits(commits)
    by_sha = {c["sha"]: c for c in ordered}
    expected = {sha for e in result["events"] for sha in e["commit_shas"]}
    if expected != set(by_sha):
        raise ValueError("수집 커밋과 기존 사건의 SHA 범위가 다릅니다. 사건을 다시 구성해야 합니다")
    indices = {c["sha"]: i for i, c in enumerate(ordered)}
    events_for_sha = defaultdict(list)
    prs_for_sha = defaultdict(set)
    issues_for_sha = defaultdict(set)
    for event in result["events"]:
        for sha in event["commit_shas"]:
            events_for_sha[sha].append(event["event_id"])
            prs_for_sha[sha].update(event.get("related_prs", []))
            issues_for_sha[sha].update(event.get("related_issues", []))
    common = {"repository_id": repo_id, "snapshot_sha": snapshot}
    for event in result["events"]:
        event.update(common)
        event["commit_order_indices"] = [indices[s] for s in event["commit_shas"]]
        # 날짜순 또는 이웃 관계를 인과관계로 표현하지 않는다.
        event["parent_shas_by_commit"] = {s: [p["sha"] for p in by_sha[s].get("parents", [])] for s in event["commit_shas"]}
    result["events"].sort(key=lambda e: min(e["commit_order_indices"]))
    for index, event in enumerate(result["events"]):
        event["sequence_index"] = index
    for doc in result["documents"]:
        doc.update(common)
        ids = doc.pop("event_id", None)
        doc["event_ids"] = list(doc.get("event_ids", []))
        if ids and ids not in doc["event_ids"]:
            doc["event_ids"].append(ids)
        doc.setdefault("commit_sha", None)
        doc.setdefault("pr_numbers", [])
        doc.setdefault("issue_numbers", [])
        doc.setdefault("parent_shas", [])
        doc.setdefault("sequence_index", None)
        if doc["type"] == "commit":
            sha = doc.get("commit_sha") or doc["document_id"].split(":")[1]
            if sha not in by_sha:
                raise ValueError("문서가 수집 범위 밖의 커밋을 참조합니다")
            doc.update(commit_sha=sha, parent_shas=[p["sha"] for p in by_sha[sha].get("parents", [])],
                       sequence_index=indices[sha], event_ids=events_for_sha[sha],
                       pr_numbers=sorted(prs_for_sha[sha]), issue_numbers=sorted(issues_for_sha[sha]))
        elif doc["type"] in ("pull_request", "issue"):
            number = int(doc["document_id"].split(":")[1])
            key = "pr_numbers" if doc["type"] == "pull_request" else "issue_numbers"
            doc[key] = [number]
            related = "related_prs" if doc["type"] == "pull_request" else "related_issues"
            doc["event_ids"] = [e["event_id"] for e in result["events"] if number in e.get(related, [])]
    result["commits"] = [{**common, "sha": c["sha"], "parent_shas": [p["sha"] for p in c.get("parents", [])],
                          "sequence_index": indices[c["sha"]]} for c in ordered]
    result["schema_version"] = "1.1"
    collection = result["collection"]
    collection["items"] = deepcopy(statuses)
    collection["missing_parent_shas"] = missing
    collection["commits_complete"] = not missing and statuses.get("commits", {}).get("status") == "complete"
    if missing:
        collection["items"]["commits"]["status"] = "partial"
        collection["items"]["commits"]["reason"] = "missing_parents"
    collection["is_truncated"] = any(s["status"] in ("failed", "partial") for s in collection["items"].values())
    return result
