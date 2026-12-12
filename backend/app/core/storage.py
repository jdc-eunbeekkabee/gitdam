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
    )
    if not client.bucket_exists(bucket_name=settings.minio_bucket):
        client.make_bucket(bucket_name=settings.minio_bucket)
    return client


def get_storage(request: Request) -> Minio:
    """라우터에서 Depends(get_storage)로 사용한다.

    동기 클라이언트라서 async 함수 안에서는 asyncio.to_thread로 호출한다.
    """
    return request.app.state.storage
