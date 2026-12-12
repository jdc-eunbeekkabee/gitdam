"""프론트와 주고받는 형식. 바꾸면 frontend/src/types/story.ts도 같이 바꾼다."""

from datetime import datetime
from typing import Literal

from pydantic import Field, HttpUrl

from app.schemas.base import CamelModel

StoryStatus = Literal[
    "PENDING", "COLLECTING", "SPLITTING", "WRITING", "DRAWING", "DONE", "FAILED"
]
StoryStyle = Literal["TRADITIONAL"]


class StoryCreate(CamelModel):
    repo_url: HttpUrl
    style: StoryStyle = "TRADITIONAL"
    # 비공개 레포를 읽을 때만 필요하다. 저장하지 않는다.
    github_token: str | None = Field(default=None, pattern=r"^[A-Za-z0-9_]*$", repr=False)


class StoryCreated(CamelModel):
    story_id: str
    status: StoryStatus


class StoryRepo(CamelModel):
    owner: str
    name: str
    head_sha: str


class Character(CamelModel):
    login: str
    role: str


class ChapterBase(CamelModel):
    order: int
    title: str
    period: str  # "2026-12-11 ~ 2026-12-12"
    commit_count: int
    content: str


class ChapterDoc(ChapterBase):
    """MongoDB에 저장하는 형식. 그림은 링크 대신 MinIO 키로 저장한다."""

    image_keys: list[str] = Field(default_factory=list)


class Chapter(ChapterBase):
    """API로 내보내는 형식."""

    images: list[str]  # 컷 순서대로 담긴 그림 링크


class StorySummary(CamelModel):
    """목록 조회용. 본문은 뺀다."""

    story_id: str = Field(validation_alias="_id")
    status: StoryStatus
    title: str | None = None
    repo: StoryRepo
    style: StoryStyle
    created_at: datetime


class Story(CamelModel):
    story_id: str = Field(validation_alias="_id")
    status: StoryStatus
    title: str | None = None
    repo: StoryRepo
    characters: list[Character]
    chapters: list[Chapter]
    moral: str | None = None
