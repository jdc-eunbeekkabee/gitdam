from app.schemas.history import CommitCluster, RepoHistory


def cluster_commits(history: RepoHistory) -> list[CommitCluster]:
    """커밋을 시간과 변경 파일 기준으로 묶어 챕터 단위로 나눈다."""
    raise NotImplementedError
