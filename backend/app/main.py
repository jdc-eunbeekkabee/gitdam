import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import AsyncMongoClient

from app.api import stories
from app.core.config import settings
from app.core.storage import create_storage


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.storage = await asyncio.to_thread(create_storage)
    async with AsyncMongoClient(settings.mongodb_uri) as client:
        app.state.db = client[settings.mongodb_db]
        yield


app = FastAPI(title="gitdam", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(stories.router, prefix="/api")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
