from app.schemas.history import RepoHistory


async def fetch_history(repo: str) -> RepoHistory:
    """GitHub API에서 커밋, PR, 이슈를 수집한다. repo는 "owner/name" 형식."""
    raise NotImplementedError
