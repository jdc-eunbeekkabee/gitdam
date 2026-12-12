from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db: str = "gitdam"
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "gitdam-media"
    minio_secure: bool = False
    github_token: str = ""
    cookie_secure: bool = False  # HTTPS로 배포하면 true
    cors_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
