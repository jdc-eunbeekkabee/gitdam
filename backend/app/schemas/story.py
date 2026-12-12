"""프론트와 주고받는 형식. 바꾸면 frontend/src/types/story.ts도 같이 바꾼다."""

from typing import Literal

from pydantic import BaseModel, HttpUrl


class StoryCreate(BaseModel):
    repo_url: HttpUrl


class Chapter(BaseModel):
    title: str
    body: str
    # 이 장의 바탕이 된 커밋
    commit_shas: list[str] = []


class Story(BaseModel):
    id: str
    repo: str  # "owner/name"
    status: Literal["pending", "ready", "failed"]
    title: str | None = None
    chapters: list[Chapter] = []
