
"""Read the PostgreSQL schema and expose it in useful formats."""

from functools import lru_cache

from app.database.connection import get_connection

SCHEMA_QUERY = """
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, ordinal_position
"""


@lru_cache(maxsize=1)
def get_schema() -> dict[str, list[str]]:
    """Read the database schema once and cache it."""

    with get_connection() as connection:
        rows = connection.execute(SCHEMA_QUERY).fetchall()

    tables: dict[str, list[str]] = {}

    for table_name, column_name, data_type in rows:
        tables.setdefault(table_name, []).append(
            f"{column_name} {data_type}"
        )

    return tables


def schema_text() -> str:
    """Return tables and columns as formatted text."""

    tables = get_schema()

    return "\n".join(
        f"{table_name}({', '.join(columns)})"
        for table_name, columns in tables.items()
    )


def table_names() -> list[str]:
    """Return table names only."""

    return sorted(get_schema().keys())
