from fastapi import Request
from pymongo.asynchronous.database import AsyncDatabase


def get_db(request: Request) -> AsyncDatabase:
    """라우터에서 Depends(get_db)로 사용한다. 연결은 main.py의 lifespan이 관리한다."""
    return request.app.state.db


async def init_db(db: AsyncDatabase) -> None:
    """서버가 시작할 때 인덱스를 만들고 중단된 작업을 정리한다."""
    # 캐시 키. 같은 레포를 동시에 요청해도 동화가 하나만 생긴다.
    await db.stories.create_index(
        [("repo.owner", 1), ("repo.name", 1), ("repo.headSha", 1), ("style", 1)], unique=True
    )
    await db.stories.create_index([("userIds", 1), ("createdAt", -1)])
    await db.users.create_index("email", unique=True)
    await db.sessions.create_index("expiresAt", expireAfterSeconds=0)

    # 생성 작업은 서버 프로세스 안에서 돌기 때문에 재시작하면 사라진다.
    # 서버를 여러 프로세스로 띄우면 다른 프로세스의 작업까지 FAILED가 되므로 그때는 바꿔야 한다.
    await db.stories.update_many(
        {"status": {"$nin": ["DONE", "FAILED"]}}, {"$set": {"status": "FAILED"}}
    )
