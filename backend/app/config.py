from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "PaperChart API"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://paperchart:paperchart@db:5432/paperchart"
    redis_url: str = "redis://redis:6379/0"
    cors_origins: str = "http://localhost:3000"
    paper_storage_path: str = "/data/papers"
    max_upload_bytes: int = 50 * 1024 * 1024

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
