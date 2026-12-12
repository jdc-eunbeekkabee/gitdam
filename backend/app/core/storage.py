import asyncio
from datetime import UTC, datetime, timedelta
from io import BytesIO

from fastapi import Request
from minio import Minio

from app.core.config import settings


def create_storage() -> Minio:
    """MinIO 클라이언트를 만들고, 버킷이 없으면 생성한다."""
    client = Minio(
        settings.minio_endpoint,
        access_key=settings.minio_access_key,
        secret_key=settings.minio_secret_key,
        secure=settings.minio_secure,
        region="us-east-1",  # MinIO 기본값. 지정해 두면 링크를 만들 때 서버에 묻지 않는다.
    )
    if not client.bucket_exists(bucket_name=settings.minio_bucket):
        client.make_bucket(bucket_name=settings.minio_bucket)
    return client


def get_storage(request: Request) -> Minio:
    """라우터에서 Depends(get_storage)로 사용한다.

    동기 클라이언트라서 async 함수 안에서는 asyncio.to_thread로 호출한다.
    """
    return request.app.state.storage


async def upload_png(storage: Minio, key: str, data: bytes) -> None:
    await asyncio.to_thread(
        storage.put_object,
        bucket_name=settings.minio_bucket,
        object_name=key,
        data=BytesIO(data),
        length=len(data),
        content_type="image/png",
    )


def image_url(storage: Minio, key: str) -> str:
    """브라우저에서 열 수 있는 링크를 만든다. 1~2시간 뒤 만료되므로 저장하지 않는다."""
    # 서명 시각을 정시로 맞춰 링크를 한 시간 동안 같게 유지한다.
    # 매번 달라지면 프론트가 폴링할 때마다 그림을 다시 받는다.
    return storage.presigned_get_object(
        bucket_name=settings.minio_bucket,
        object_name=key,
        expires=timedelta(hours=2),
        request_date=datetime.now(UTC).replace(minute=0, second=0, microsecond=0),
    )
