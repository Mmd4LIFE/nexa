from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Nexa"
    app_env: str = "development"
    app_secret_key: str = Field(default="dev-secret-change-me")
    public_base_url: str = "http://localhost:8080"
    cors_origins: str = "http://localhost:5173,http://localhost:8080"

    telegram_bot_token: str = ""
    telegram_bot_username: str = "nexadating_bot"
    init_data_max_age_seconds: int = 86400

    dev_auth_enabled: bool = True
    dev_auth_secret: str = "dev-only-change-me"

    database_url: str = "postgresql+asyncpg://nexa:nexa@db:5432/nexa"

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    s3_endpoint_url: str = "http://minio:9000"
    s3_public_endpoint_url: str = "http://localhost:9000"
    s3_access_key: str = "nexa_minio"
    s3_secret_key: str = "nexa_minio_secret"
    s3_bucket: str = "nexa-media"
    s3_region: str = "us-east-1"
    media_url_ttl_seconds: int = 7 * 24 * 3600

    session_ttl_seconds: int = 2592000
    session_cookie_name: str = "nexa_session"
    session_cookie_secure: bool = False

    rate_limit_anon_per_minute: int = 20
    rate_limit_auth_per_minute: int = 120

    admin_email: str = "admin@nexa.local"
    admin_password: str = "change-me-admin"

    log_level: str = "INFO"

    skip_window_hours: int = 72
    max_upload_bytes: int = 5 * 1024 * 1024
    max_images_per_post: int = 1
    max_profile_photos: int = 1
    metabase_db_password: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sync_database_url(self) -> str:
        return self.database_url.replace("+asyncpg", "")


@lru_cache
def get_settings() -> Settings:
    return Settings()
