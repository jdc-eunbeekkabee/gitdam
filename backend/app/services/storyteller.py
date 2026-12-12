from pydantic import BaseModel

from app.llm.base import LLMClient
from app.schemas.history import CommitCluster, RepoHistory
from app.schemas.story import ChapterDoc, Character


class ChapterDraft(BaseModel):
    title: str
    content: str


class StoryFrame(BaseModel):
    title: str
    characters: list[Character]
    moral: str


async def write_chapter(cluster: CommitCluster, llm: LLMClient) -> ChapterDraft:
    """커밋 묶음 하나를 전래동화 한 장으로 각색한다.

    rag.retriever로 비슷한 동화 원문을 찾아 문체 예시로 프롬프트에 넣는다.
    """
    raise NotImplementedError


async def write_frame(
    history: RepoHistory, chapters: list[ChapterDoc], llm: LLMClient
) -> StoryFrame:
    """완성된 챕터를 바탕으로 동화 제목, 등장인물, 교훈을 정한다."""
    raise NotImplementedError
