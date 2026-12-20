"""Application settings, loaded from environment variables (prefix SENTINEL_)."""
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="SENTINEL_", env_file=".env", extra="ignore")

    app_name: str = "SENTINEL"
    environment: str = "development"  # development | test | production
    database_url: str = "postgresql+psycopg2://sentinel:sentinel@db:5432/sentinel"
    secret_key: str = "change-me"  # must be overridden outside development
    log_level: str = "INFO"
    # Safety defaults: scanning stays disabled until scope enforcement exists (Milestone 3).
    scanning_enabled: bool = False
    max_concurrent_scans: int = 2

    def validate_for_runtime(self) -> None:
        if self.environment == "production" and self.secret_key == "change-me":
            raise RuntimeError("SENTINEL_SECRET_KEY must be set in production")


@lru_cache
def get_settings() -> Settings:
    return Settings()
