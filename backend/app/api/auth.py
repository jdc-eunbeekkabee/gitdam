from datetime import UTC, datetime
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pymongo.asynchronous.database import AsyncDatabase
from pymongo.errors import DuplicateKeyError

from app.core.auth import (
    SESSION_COOKIE,
    SESSION_TTL,
    create_session,
    delete_session,
    get_current_user,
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
        "_id": str(uuid4()),
        "email": body.email,
        "password": await hash_password(body.password),
        "nickname": body.nickname,
        "createdAt": datetime.now(UTC),
    }
    try:
        await db.users.insert_one(user)
    except DuplicateKeyError:
        raise HTTPException(status.HTTP_409_CONFLICT, "이미 사용 중인 이메일입니다") from None
    return User.model_validate(user)


@router.post("/signin")
async def signin(body: SignIn, response: Response, db: Db) -> User:
    user = await db.users.find_one({"email": body.email})
    if user is None or not await verify_password(body.password, user["password"]):
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "이메일 또는 비밀번호가 올바르지 않습니다"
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


<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> 8f435a4 (feat: 로그인한 사용자 정보 조회 API 추가 (#8))
@router.get("/me")
async def me(user: Annotated[User, Depends(get_current_user)]) -> User:
    """로그인한 사용자의 정보를 돌려준다. 로그인하지 않았으면 401이다."""
    return user


<<<<<<< HEAD
=======
>>>>>>> e490114 (feat: 회원가입, 로그인, 로그아웃 API 추가 (#4))
=======
>>>>>>> 8f435a4 (feat: 로그인한 사용자 정보 조회 API 추가 (#8))
@router.get("/signout", status_code=status.HTTP_204_NO_CONTENT)
async def signout(
    response: Response,
    db: Db,
    token: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None,
) -> None:
    if token:
        await delete_session(db, token)
    response.delete_cookie(SESSION_COOKIE)
