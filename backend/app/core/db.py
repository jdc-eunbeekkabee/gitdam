from fastapi import Request
from pymongo.asynchronous.database import AsyncDatabase


def get_db(request: Request) -> AsyncDatabase:
    """라우터에서 Depends(get_db)로 사용한다. 연결은 main.py의 lifespan이 관리한다."""
    return request.app.state.db
