"""Application configuration via environment variables."""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ── Database ──────────────────────────────────────────────────────────────
    DATABASE_URL: str = "sqlite+aiosqlite:///./music.db"

    # ── Security ──────────────────────────────────────────────────────────────
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION_USE_RANDOM_32_BYTES"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days

    # ── CORS ──────────────────────────────────────────────────────────────────
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]

    # ── ListenBrainz ─────────────────────────────────────────────────────────
    LISTENBRAINZ_CLIENT_ID: str = ""
    LISTENBRAINZ_CLIENT_SECRET: str = ""
    LISTENBRAINZ_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/listenbrainz/callback"
    LISTENBRAINZ_API_BASE: str = "https://api.listenbrainz.org/1"
    LISTENBRAINZ_AUTH_BASE: str = "https://listenbrainz.org"

    # ── MusicBrainz ──────────────────────────────────────────────────────────
    MUSICBRAINZ_API_BASE: str = "https://musicbrainz.org/ws/2"
    MUSICBRAINZ_USER_AGENT: str = "OpenMusicBrainz/1.0.0 (https://github.com/your-org/open-music-ecosystem)"

    # ── Storage ───────────────────────────────────────────────────────────────
    DATA_DIR: str = "./data"
    MAX_UPLOAD_SIZE_MB: int = 50


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
