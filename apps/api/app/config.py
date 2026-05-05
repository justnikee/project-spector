from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Project Specter API"
    app_env: str = Field(default="development")
    api_prefix: str = "/api"
    app_version: str = "0.1.0"
    database_url: str = "postgresql+asyncpg://specter:specter@localhost:5432/specter"
    redis_url: str = "redis://localhost:6379/0"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    auto_create_tables: bool = True
    redis_event_history_limit: int = 100
    scheduler_enabled: bool = True
    scheduler_poll_interval_seconds: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
