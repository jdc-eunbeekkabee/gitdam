import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import AsyncMongoClient

from app.api import auth, stories
from app.core.config import settings
from app.core.db import init_db
from app.core.storage import create_storage


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.storage = await asyncio.to_thread(create_storage)
    async with AsyncMongoClient(settings.mongodb_uri, tz_aware=True) as client:
        app.state.db = client[settings.mongodb_db]
        await init_db(app.state.db)
        yield


app = FastAPI(title="gitdam", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,  # 로그인 쿠키
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router, prefix="/api")
app.include_router(stories.router, prefix="/api")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
