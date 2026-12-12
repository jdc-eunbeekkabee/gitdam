from typing import Annotated

from pydantic import AfterValidator, EmailStr, Field, StringConstraints

from app.schemas.base import CamelModel


def _fits_bcrypt(password: str) -> str:
    # bcrypt는 72바이트까지만 처리한다. 한글은 한 글자가 3바이트다.
    if len(password.encode()) > 72:
        raise ValueError("비밀번호가 너무 깁니다")
    return password


Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]


class SignUp(CamelModel):
    user_id: Name
    password: Annotated[str, Field(min_length=8, repr=False), AfterValidator(_fits_bcrypt)]
    email: EmailStr
    nickname: Name


class SignIn(CamelModel):
    user_id: Annotated[str, StringConstraints(strip_whitespace=True)]
    password: str = Field(repr=False)


class User(CamelModel):
    user_id: str = Field(validation_alias="_id")
    email: str
    nickname: str
