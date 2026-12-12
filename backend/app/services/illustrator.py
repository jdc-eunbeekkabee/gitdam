from app.schemas.story import ChapterDoc, Character

# 챕터당 그림 수
CUTS_PER_CHAPTER = 1


async def draw_cut(chapter: ChapterDoc, characters: list[Character], cut: int) -> bytes:
    """챕터 글을 바탕으로 cut번째(1부터) 그림을 그려 PNG 바이트로 돌려준다.

    한 장이 실패하면 예외를 던진다. 파이프라인이 그 그림만 빼고 계속 진행한다.
    """
    raise NotImplementedError
