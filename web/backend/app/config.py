"""Cau hinh moi truong cho FastAPI Backend."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_ROOT_ENV = Path(__file__).resolve().parents[3] / ".env"


class Settings(BaseSettings):
    """Doc bien moi truong tu .env hoac he thong."""

    app_name: str = "DStock M1-M2-M3 Read-Only API"
    run_version: str = "M3_10Y_CANONICAL_2016_2025"
    supabase_url: str = ""
    supabase_anon_key: str = ""
    cors_origins: str = "http://localhost:3000"
    cors_origin_regex: str = ""
    cache_ttl_seconds: int = 3600

    model_config = SettingsConfigDict(
        env_file=(str(_ROOT_ENV), ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        """Chuyen chuoi CORS_ORIGINS thanh danh sach domain hop le."""
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Tra ve singleton Settings."""
    return Settings()
