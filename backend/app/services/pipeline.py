from app.llm.base import LLMClient
from app.schemas.story import Chapter
from app.services.clustering import cluster_commits
from app.services.github import fetch_history
from app.services.storyteller import write_chapter


async def generate_story(repo: str, llm: LLMClient) -> list[Chapter]:
    """수집 → 챕터 묶기 → 각색."""
    history = await fetch_history(repo)
    return [await write_chapter(c, llm) for c in cluster_commits(history)]
