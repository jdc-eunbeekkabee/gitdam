from uuid import UUID

import pytest

from app.core.auth import SESSION_COOKIE

USER = {"email": "Kim@Example.com", "password": "password1", "nickname": "김"}
CREDENTIALS = {"email": "kim@example.com", "password": "password1"}


def test_signup_hashes_password(client, db):
    r = client.post("/api/signup", json=USER)
    assert r.status_code == 201
    user = db.users.find_one()
    assert r.json() == {"userId": user["_id"], "email": "kim@example.com", "nickname": "김"}
    assert UUID(user["_id"])
    assert user["password"].startswith("$2b$")


def test_signup_rejects_duplicate_email(client):
    client.post("/api/signup", json=USER)
    r = client.post("/api/signup", json=USER | {"email": "kim@example.com", "nickname": "이"})
    assert r.status_code == 409


@pytest.mark.parametrize(
    "invalid",
    [{"password": "short"}, {"password": "가" * 25}, {"email": "not-email"}, {"nickname": " "}],
)
def test_signup_rejects_invalid_input(client, invalid):
    assert client.post("/api/signup", json=USER | invalid).status_code == 422


def test_signin_then_signout(client):
    assert client.get("/api/me").status_code == 401

    user = client.post("/api/signup", json=USER).json()
    r = client.post("/api/signin", json=CREDENTIALS)
    assert r.status_code == 200
    assert r.json() == user
    assert "HttpOnly" in r.headers["set-cookie"]
    assert client.get("/api/me").json() == user

    token = client.cookies[SESSION_COOKIE]
    assert client.get("/api/signout").status_code == 204
    assert SESSION_COOKIE not in client.cookies
    # 쿠키를 따로 보관해 뒀어도 로그아웃 후에는 쓸 수 없다
    client.cookies.set(SESSION_COOKIE, token)
    assert client.get("/api/me").status_code == 401


def test_signin_rejects_wrong_credentials(client):
    client.post("/api/signup", json=USER)
    for wrong in ({"password": "wrong-password"}, {"email": "nobody@example.com"}):
        assert client.post("/api/signin", json=CREDENTIALS | wrong).status_code == 401
