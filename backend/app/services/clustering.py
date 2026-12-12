from pydantic import Field

from app.schemas.history import CommitCluster, RepoHistory


class StoryCluster(CommitCluster):
    events: list[dict] = Field(default_factory=list)
    documents: list[dict] = Field(default_factory=list)


def cluster_commits(history: RepoHistory) -> list[CommitCluster]:
    """수집 사건을 유지하며 순서와 장 수 예산에 맞춰 전체 커밋을 배정한다."""
    if not history.commits:
        raise ValueError("이야기로 만들 커밋이 없습니다")
    by_sha = {c.sha: c for c in history.commits}
    if len(by_sha) != len(history.commits):
        raise ValueError("중복 SHA가 있습니다")
    positions = {c.sha: i for i, c in enumerate(history.commits)}
    # 전체 사건을 먼저 보존한다. 사건이 없는 기존 인터페이스는 커밋 단위로 대체한다.
    events = getattr(history, "events", [])
    units, covered = [], set()
    for event in events:
        shas = event["commit_shas"]
        if (
            not shas
            or len(set(shas)) != len(shas)
            or any(s not in by_sha or s in covered for s in shas)
        ):
            raise ValueError("사건의 커밋 연결이 누락되거나 중복됐습니다")
        covered.update(shas)
        units.append((sorted(shas, key=positions.get), [event]))
    units.extend(([c.sha], []) for c in history.commits if c.sha not in covered)
    units.sort(key=lambda unit: min(positions[s] for s in unit[0]))
    # 교차하는 PR 범위는 한 흐름으로 합쳐 장 사이의 순서 역전을 막는다.
    merged = []
    for shas, rows in units:
        if merged and min(positions[s] for s in shas) <= max(
            positions[s] for s in merged[-1][0]
        ):
            merged[-1][0].extend(shas)
            merged[-1][1].extend(rows)
        else:
            merged.append((list(shas), list(rows)))
    target = min(len(merged), min(15, 10 + max(0, len(events) - 100) // 50))
    documents = getattr(history, "documents", [])
    clusters, current_shas, current_events = [], [], []
    remaining = sum(len(shas) for shas, _ in merged)
    for i, (shas, rows) in enumerate(merged):
        current_shas.extend(shas)
        current_events.extend(rows)
        slots = target - len(clusters)
        # 사건을 나누지 않고 남은 장에도 최소 한 사건을 확보한다.
        close = slots > 1 and (
            len(current_shas) >= remaining / slots or len(merged) - i - 1 == slots - 1
        )
        if close or i == len(merged) - 1:
            keys = set(current_shas)
            event_ids = {e["event_id"] for e in current_events}
            docs = [
                d
                for d in documents
                if d.get("commit_sha") in keys
                or event_ids.intersection(d.get("event_ids", []))
            ]
            clusters.append(
                StoryCluster(
                    commits=[
                        by_sha[s] for s in sorted(current_shas, key=positions.get)
                    ],
                    events=current_events,
                    documents=docs,
                )
            )
            remaining -= len(current_shas)
            current_shas, current_events = [], []
    return clusters
