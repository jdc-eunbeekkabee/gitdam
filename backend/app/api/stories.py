from fastapi import APIRouter, HTTPException, status

from app.schemas.story import Story, StoryCreate

router = APIRouter(prefix="/stories", tags=["stories"])


@router.post("", status_code=status.HTTP_202_ACCEPTED)
async def create_story(body: StoryCreate) -> Story:
    """동화 생성을 시작하고 status=pending인 Story를 바로 돌려준다."""
    # TODO: 캐시 조회 → 없으면 저장 후 백그라운드로 pipeline.generate_story 실행
    raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED, "아직 구현되지 않았습니다")


@router.get("/{story_id}")
async def get_story(story_id: str) -> Story:
    """프론트가 status가 ready가 될 때까지 폴링한다."""
    # TODO: MongoDB stories 컬렉션에서 조회
    raise HTTPException(status.HTTP_501_NOT_IMPLEMENTED, "아직 구현되지 않았습니다")
