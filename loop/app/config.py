
"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from functools import lru_cache

from dotenv import load_dotenv

load_dotenv()


class ConfigError(RuntimeError):
    """Raised when application configuration is invalid."""


@dataclass(frozen=True)
class Settings:
    database_url: str
    groq_api_key: str
    model: str
    max_rows: int
    statement_timeout_ms: int


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load and validate application settings."""

    database_url = os.getenv("DATABASE_URL", "").strip()
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()

    missing = [
        name
        for name, value in (
            ("DATABASE_URL", database_url),
            ("GROQ_API_KEY", groq_api_key),
        )
        if not value
    ]

    if missing:
        raise ConfigError(
            f"Missing required settings: {', '.join(missing)}. "
            "Copy .env.example to .env and fill it in."
        )

    try:
        max_rows = int(os.getenv("MAX_ROWS", "500"))
        statement_timeout_ms = int(
            os.getenv("STATEMENT_TIMEOUT_MS", "10000")
        )
    except ValueError as exc:
        raise ConfigError("MAX_ROWS and STATEMENT_TIMEOUT_MS must be integers.") from exc

    if max_rows <= 0 or statement_timeout_ms <= 0:
        raise ConfigError("MAX_ROWS and STATEMENT_TIMEOUT_MS must be positive.")

    return Settings(
        database_url=database_url,
        groq_api_key=groq_api_key,
        model=os.getenv("MODEL", "openai/gpt-oss-120b").strip(),
        max_rows=max_rows,
        statement_timeout_ms=statement_timeout_ms,
    )
