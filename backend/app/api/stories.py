import asyncio
from collections.abc import AsyncIterable
from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.sse import EventSourceResponse
from minio import Minio
from pymongo import ReturnDocument
from pymongo.asynchronous.database import AsyncDatabase

from app.core.auth import get_current_user
from app.core.db import get_db
from app.core.storage import get_storage, image_url
from app.schemas.story import Story, StoryCreate, StoryCreated, StorySummary
from app.schemas.user import User
from app.services.github import GitHubError, get_repo, parse_repo_url
from app.services.pipeline import generate_story

router = APIRouter(prefix="/stories", tags=["stories"])
Db = Annotated[AsyncDatabase, Depends(get_db)]
Storage = Annotated[Minio, Depends(get_storage)]
CurrentUser = Annotated[User, Depends(get_current_user)]

# SSE로 변화를 보내기 위해 DB를 확인하는 간격(초)
WATCH_INTERVAL = 1.0


def _to_story(doc: dict, storage: Minio) -> Story:
    """저장된 그림 키를 링크로 바꿔 응답 형식으로 만든다."""
    for chapter in doc["chapters"]:
        chapter["images"] = [image_url(storage, key) for key in chapter["imageKeys"]]
    return Story.model_validate(doc)


async def _find_own_story(story_id: str, db: Db, user: CurrentUser) -> dict:
    """본인이 요청한 동화를 찾는다."""
    doc = await db.stories.find_one({"_id": story_id, "userIds": user.user_id})
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "동화를 찾을 수 없습니다")
    return doc


OwnStory = Annotated[dict, Depends(_find_own_story)]


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def create_story(
    body: StoryCreate, background: BackgroundTasks, db: Db, storage: Storage, user: CurrentUser
) -> StoryCreated:
    """동화 생성을 시작한다. 같은 커밋 시점의 동화가 이미 있으면 그것을 돌려준다."""
    token = body.github_token or None
    try:
        # 캐시가 있어도 레포 접근 권한은 매번 먼저 확인한다
        repo = await get_repo(*parse_repo_url(body.repo_url), token)
    except GitHubError as e:
        raise HTTPException(e.status_code, e.message) from e

    new_id = str(uuid4())
    story = await db.stories.find_one_and_update(
        {
            "repo.owner": repo.owner,
            "repo.name": repo.name,
            "repo.headSha": repo.head_sha,
            "style": body.style,
        },
        {
            "$addToSet": {"userIds": user.user_id},
            "$set": {"repo.private": repo.private},
            "$setOnInsert": {
                "_id": new_id,
                "status": "PENDING",
                "title": None,
                "characters": [],
                "chapters": [],
                "moral": None,
                "createdAt": datetime.now(UTC),
            },
        },
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )

    should_start = story["_id"] == new_id
    if story["status"] == "FAILED":
        # 실패한 동화는 다시 만든다. 동시에 요청해도 한 번만 시작되도록 상태를 조건에 넣는다.
        retried = await db.stories.update_one(
            {"_id": story["_id"], "status": "FAILED"},
            {
                "$set": {
                    "status": "PENDING",
                    "title": None,
                    "characters": [],
                    "chapters": [],
                    "moral": None,
                }
            },
        )
        should_start = retried.modified_count == 1
        story["status"] = "PENDING"

    if should_start:
        background.add_task(generate_story, db, storage, story["_id"], repo, token)
    return StoryCreated(story_id=story["_id"], status=story["status"])


@router.get("")
async def list_stories(db: Db, user: CurrentUser) -> list[StorySummary]:
    """로그인한 사용자가 요청했던 동화를 최신순으로 모두 돌려준다."""
    cursor = db.stories.find({"userIds": user.user_id}, {"chapters": 0}).sort("createdAt", -1)
    return [StorySummary.model_validate(doc) async for doc in cursor]


@router.get("/{story_id}")
async def get_story(doc: OwnStory, storage: Storage) -> Story:
    """본인이 요청한 동화를 조회한다."""
    return _to_story(doc, storage)


@router.get("/{story_id}/events", response_class=EventSourceResponse)
async def watch_story(doc: OwnStory, db: Db, storage: Storage) -> AsyncIterable[Story]:
    """동화가 바뀔 때마다 전체 내용을 SSE로 보낸다. 연결하면 현재 상태를 바로 보낸다.

    DONE이나 FAILED를 보내면 끝난다. 브라우저는 끊긴 연결을 다시 맺으므로
    클라이언트가 이때 close()를 호출해야 한다.
    """
    last = None
    while doc is not None:
        story = _to_story(doc, storage)
        if story != last:
            yield story
            last = story
        if story.status in ("DONE", "FAILED"):
            return
        await asyncio.sleep(WATCH_INTERVAL)
        doc = await db.stories.find_one({"_id": story.story_id})


@router.get("/{story_id}/share")
async def get_shared_story(story_id: str, db: Db, storage: Storage) -> Story:
    """링크를 아는 사람은 로그인 없이 볼 수 있다. 비공개 레포의 동화도 포함된다."""
    doc = await db.stories.find_one({"_id": story_id, "status": "DONE"})
    if doc is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "동화를 찾을 수 없습니다")
    return _to_story(doc, storage)
