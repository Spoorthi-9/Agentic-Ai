"""
Centralized application configuration.

All environment-driven settings live here so the rest of the codebase
never touches os.environ directly. This keeps configuration testable
and makes it trivial to swap LLM providers or databases later.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "CareerPilot AI"
    ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # --- Security ---
    SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24h

    # --- CORS ---
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # --- Database ---
    # Defaults to local SQLite so the project runs with zero setup.
    # Set DATABASE_URL to a postgres:// DSN in production.
    DATABASE_URL: str = "sqlite:///./careerpilot.db"

    # --- LLM Provider ---
    # Modular by design: LLM_PROVIDER selects the backend implementation
    # inside app/ai/llm_client.py without touching any agent code.
    LLM_PROVIDER: str = "anthropic"  # anthropic | openai | gemini
    ANTHROPIC_API_KEY: str = ""
    ANTHROPIC_MODEL: str = "claude-sonnet-4-6"
    OPENAI_API_KEY: str = ""
    GEMINI_API_KEY: str = ""

    # --- File storage ---
    UPLOAD_DIR: str = "uploads"
    MAX_UPLOAD_MB: int = 10

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    """Cached settings accessor - avoids re-parsing .env on every call."""
    return Settings()


settings = get_settings()
