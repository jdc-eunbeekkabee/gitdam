from typing import Annotated

from pydantic import AfterValidator, EmailStr, Field, StringConstraints

from app.schemas.base import CamelModel


def _fits_bcrypt(password: str) -> str:
    # bcrypt는 72바이트까지만 처리한다. 한글은 한 글자가 3바이트다.
    if len(password.encode()) > 72:
        raise ValueError("비밀번호가 너무 깁니다")
    return password


Nickname = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]
# 대소문자만 다른 주소로 중복 가입하거나 로그인에 실패하지 않게 소문자로 맞춘다
Email = Annotated[EmailStr, AfterValidator(str.lower)]


class SignUp(CamelModel):
    email: Email
    password: Annotated[str, Field(min_length=8, repr=False), AfterValidator(_fits_bcrypt)]
    nickname: Nickname


class SignIn(CamelModel):
    email: Email
    password: str = Field(repr=False)


class User(CamelModel):
    user_id: str = Field(validation_alias="_id")
    email: str
    nickname: str
