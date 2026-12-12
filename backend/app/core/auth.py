import asyncio
import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Annotated

import bcrypt
from fastapi import Cookie, Depends, HTTPException, status
from pymongo.asynchronous.database import AsyncDatabase

from app.core.db import get_db
from app.schemas.user import User

SESSION_COOKIE = "gitdam_session"
SESSION_TTL = timedelta(days=7)


async def hash_password(password: str) -> str:
    # bcrypt는 일부러 느리므로 이벤트 루프 밖에서 돌린다
    hashed = await asyncio.to_thread(bcrypt.hashpw, password.encode(), bcrypt.gensalt())
    return hashed.decode()


async def verify_password(password: str, hashed: str) -> bool:
    raw = password.encode()
    if len(raw) > 72:
        return False
    return await asyncio.to_thread(bcrypt.checkpw, raw, hashed.encode())


def _session_id(token: str) -> str:
    # DB가 유출돼도 세션을 도용할 수 없도록 해시만 저장한다
    return hashlib.sha256(token.encode()).hexdigest()


async def create_session(db: AsyncDatabase, user_id: str) -> str:
    token = secrets.token_urlsafe(32)
    await db.sessions.insert_one(
        {
            "_id": _session_id(token),
            "userId": user_id,
            "expiresAt": datetime.now(UTC) + SESSION_TTL,
        }
    )
    return token


async def delete_session(db: AsyncDatabase, token: str) -> None:
    await db.sessions.delete_one({"_id": _session_id(token)})


async def get_current_user(
    db: Annotated[AsyncDatabase, Depends(get_db)],
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> User:
    """로그인이 필요한 라우터에서 Depends로 사용한다."""
    if token:
        session = await db.sessions.find_one(
            {"_id": _session_id(token), "expiresAt": {"$gt": datetime.now(UTC)}}
        )
        if session and (user := await db.users.find_one({"_id": session["userId"]})):
            return User.model_validate(user)
    raise HTTPException(status.HTTP_401_UNAUTHORIZED, "로그인이 필요합니다")
