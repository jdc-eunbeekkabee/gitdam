import logging

from minio import Minio
from pymongo.asynchronous.database import AsyncDatabase

from app.core.storage import upload_png
from app.llm.base import create_llm
from app.schemas.history import CommitCluster
from app.schemas.story import ChapterDoc, Character
from app.services.clustering import cluster_commits
from app.services.github import Repo, fetch_history
from app.services.illustrator import CUTS_PER_CHAPTER, draw_cut
from app.services.storyteller import (
    plan_story,
    summarize_cluster,
    write_chapter,
    write_frame,
)

logger = logging.getLogger("uvicorn.error")


async def generate_story(
    db: AsyncDatabase, storage: Minio, story_id: str, repo: Repo, token: str | None
) -> None:
    """수집 → 챕터 묶기 → 각색 → 그림. 단계마다 status를 갱신하고 챕터는 완성되는 대로 저장한다."""

    async def save(**fields) -> None:
        await db.stories.update_one({"_id": story_id}, {"$set": fields})

    try:
        await save(status="COLLECTING")
        history = await fetch_history(repo, token)

        await save(status="SPLITTING")
        clusters = cluster_commits(history)

        await save(status="WRITING")
        llm = create_llm()
        facts = [await summarize_cluster(cluster, llm) for cluster in clusters]
        plan = await plan_story(history, clusters, facts, llm)
        chapters: list[ChapterDoc] = []
        for order, cluster in enumerate(clusters, start=1):
            draft = await write_chapter(
                cluster,
                llm,
                plan=plan,
                facts=facts[order - 1],
                order=order,
                previous=chapters[-1].content if chapters else "",
            )
            chapters.append(
                ChapterDoc(
                    order=order,
                    title=draft.title,
                    period=_period(cluster),
                    commit_count=len(cluster.commits),
                    content=draft.content,
                )
            )
            await save(chapters=[c.model_dump(by_alias=True) for c in chapters])

        frame = await write_frame(history, chapters, llm, plan=plan)
        # 그림을 그리는 동안 글부터 읽을 수 있게 먼저 저장한다
        await save(status="DRAWING", **frame.model_dump(by_alias=True))
        await _draw_chapters(db, storage, story_id, chapters, frame.characters)
        await save(status="DONE")
    except Exception:
        logger.exception("동화 생성 실패: %s", story_id)
        await save(status="FAILED")


async def _draw_chapters(
    db: AsyncDatabase,
    storage: Minio,
    story_id: str,
    chapters: list[ChapterDoc],
    characters: list[Character],
) -> None:
    """그림을 한 장씩 그려 저장한다. 실패한 그림은 빼고 계속한다."""
    for chapter in chapters:
        for cut in range(1, CUTS_PER_CHAPTER + 1):
            key = f"stories/{story_id}/{chapter.order}/{cut}.png"
            try:
                await upload_png(storage, key, await draw_cut(chapter, characters, cut))
            except Exception:
                logger.exception("그림 생성 실패: %s", key)
                continue
            # 업로드가 끝난 그림만 동화에 연결한다
            await db.stories.update_one(
                {"_id": story_id, "chapters.order": chapter.order},
                {"$push": {"chapters.$.imageKeys": key}},
            )


def _period(cluster: CommitCluster) -> str:
    dates = [c.committed_at.date() for c in cluster.commits]
    return f"{min(dates)} ~ {max(dates)}"
