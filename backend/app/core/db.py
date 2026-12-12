from fastapi import Request
from pymongo.asynchronous.database import AsyncDatabase


def get_db(request: Request) -> AsyncDatabase:
    """라우터에서 Depends(get_db)로 사용한다. 연결은 main.py의 lifespan이 관리한다."""
    return request.app.state.db


async def init_db(db: AsyncDatabase) -> None:
    """서버가 시작할 때 인덱스를 만든다."""
    await db.users.create_index("email", unique=True)
    # 만료된 세션을 자동으로 지운다
    await db.sessions.create_index("expiresAt", expireAfterSeconds=0)
