
from contextlib import contextmanager
from typing import Iterator

import psycopg

from app.config import ConfigError, get_settings


@contextmanager
def get_connection() -> Iterator[psycopg.Connection]:
    """Yield a connection and close it when the block ends."""

    settings = get_settings()

    with psycopg.connect(settings.database_url) as connection:
        yield connection


def ping() -> bool:
    """Check whether PostgreSQL is reachable."""

    try:
        with get_connection() as connection:
            connection.execute("SELECT 1")

    except (psycopg.Error, ConfigError):
        return False

    return True
