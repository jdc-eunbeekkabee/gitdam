"""API 테스트는 실제 MongoDB가 필요하다(docker compose up -d mongo)."""

import pytest
from fastapi.testclient import TestClient
from pymongo import MongoClient

from app.core.config import settings
from app.main import app


@pytest.fixture
def db(monkeypatch):
    monkeypatch.setattr(settings, "mongodb_db", "gitdam_test")
    with MongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=3000) as client:
        client.drop_database("gitdam_test")
        yield client["gitdam_test"]
        client.drop_database("gitdam_test")


@pytest.fixture
def client(db, monkeypatch):
    monkeypatch.setattr("app.main.create_storage", lambda: None)
    with TestClient(app) as c:
        yield c
