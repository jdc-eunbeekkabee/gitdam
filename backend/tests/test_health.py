from fastapi.testclient import TestClient

from app.main import app


def test_health():
    # with 없이 쓰면 lifespan이 돌지 않아 MongoDB 없이도 테스트된다
    response = TestClient(app).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
