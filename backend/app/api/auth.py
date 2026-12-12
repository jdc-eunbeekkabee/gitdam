from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.auth import (
    SESSION_COOKIE,
    SESSION_TTL,
    create_session,
    delete_session,
    hash_password,
    verify_password,
)
from app.core.config import settings
from app.core.db import get_db
from app.schemas.user import SignIn, SignUp, User

router = APIRouter(tags=["auth"])
Db = Annotated[AsyncDatabase, Depends(get_db)]


@router.post("/signup", status_code=status.HTTP_201_CREATED)
async def signup(body: SignUp, db: Db) -> User:
    user = {
        "_id": body.user_id,
        "email": body.email.lower(),
        "password": await hash_password(body.password),
        "nickname": body.nickname,
        "createdAt": datetime.now(UTC),
    }
    try:
        await db.users.insert_one(user)
    except DuplicateKeyError:
        raise HTTPException(
            status.HTTP_409_CONFLICT, "이미 사용 중인 아이디 또는 이메일입니다"
        ) from None
    return User.model_validate(user)


@router.post("/signin")
async def signin(body: SignIn, response: Response, db: Db) -> User:
    user = await db.users.find_one({"_id": body.user_id})
    if user is None or not await verify_password(body.password, user["password"]):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "아이디 또는 비밀번호가 올바르지 않습니다"
        )
    response.set_cookie(
        SESSION_COOKIE,
        await create_session(db, user["_id"]),
        max_age=int(SESSION_TTL.total_seconds()),
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
    )
    return User.model_validate(user)


@router.get("/signout", status_code=status.HTTP_204_NO_CONTENT)
async def signout(
    response: Response,
    db: Db,
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> None:
    if token:
        await delete_session(db, token)
    response.delete_cookie(SESSION_COOKIE)
