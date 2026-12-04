"""Run one read-only query and return the rows as a DataFrame.

This is the guard. The model writes the SQL, so nothing it produces is
trusted: the text is checked before it reaches Postgres, the transaction is
read-only, the statement has a time limit, and the row cap is applied outside
the query so the model cannot remove it.
"""

import re
from decimal import Decimal

import pandas as pd

from app.config import get_settings
from app.database.connection import get_connection

ALLOWED_START = {"select", "with"}

FORBIDDEN_INSIDE = re.compile(
    r"\b("
    r"insert\s+into|update\s+[\w\.\"]+\s+set|delete\s+from|"
    r"drop\s+\w+|alter\s+\w+|truncate\s+\w+|create\s+\w+|"
    r"grant\s+\w+|revoke\s+\w+|copy\s+\w+\s+(?:from|to)|"
    r"pg_read_file|pg_read_binary_file|pg_ls_dir|pg_sleep|"
    r"dblink|lo_import|lo_export"
    r")\b",
    re.IGNORECASE,
)

class QueryRejected(Exception):
    """The SQL failed the guard and was never sent to the database."""

def clean_sql(sql :str)->str:
    """Strip code fences, the trailing semicolon and stray whitespace."""
    text = sql.strip()
    text = re.sub(r"^```[a-zA-Z]*\s*", "", text)
    text = re.sub(r"```\s*$", "", text)
    return text.strip().rstrip(";").strip()

def first_word(sql:str)->str:
    """The first word of the statement, lowercased, or '' if there is none."""
    words= sql.split()
    return words[0].lower() if words else ""

def validate(sql: str) -> str:
    """Return the cleaned SQL if it is one read-only statement, else raise."""
    
    text = clean_sql(sql)
    if not text:
       raise QueryRejected("The query was empty.")
    
    start = first_word(text)
    if start not in ALLOWED_START:
        raise QueryRejected(f"Only SELECT or WITH queries are allowed, not '{start}'.")

    if ";" in text:
        raise QueryRejected("Only one statement at a time is allowed.")

    match= FORBIDDEN_INSIDE.search(text)
    if match:
        raise QueryRejected(f"This query would change data or read files ('{match.group(0)}'), "
            "so it was blocked.")

    return text


def wrap(sql: str, max_rows: int)-> str:
    """Put the query inside a subquery so the row cap cannot be removed."""
    return f"select * from (\n{sql}\n) as answer limit {max_rows}"


def decimals_to_float(rows: pd.DataFrame)-> pd.DataFrame:
    """Turn Postgres numeric columns into floats.
    psycopg returns numeric as decimal.Decimal, which pandas keeps as object
    dtype. A money column then looks like text: no chart, and sorting is
    wrong. Floats are fine for display; keep Decimal if you ever add up money
    for real.
    """

    for name in rows.columns:
        series= rows[name]
        if series.dtype != object:
            continue
        sample = series.dropna().head(20)
        if len(sample) and all(isinstance(value, Decimal)for value in sample):
            rows[name] = series.astype(float)
    return rows

def run_query(sql:str)-> pd.DataFrame:
    """Validate the SQL, run it read-only with a time limit, return the rows."""
    settings= get_settings()
    text = validate(sql)

    with get_connection() as connection:
        with connection.cursor() as cursor:
            # Must be the first statement of the transaction: psycopg3 opens
            # the transaction here, so Postgres accepts it.
            cursor.execute("set transaction read only")
            cursor.execute(f"set statement_timeout = {settings.statement_timeout_ms}")
            cursor.execute(wrap(text, settings.max_rows))
            columns = [column.name for column in cursor.description]
            rows = cursor.fetchall()

    return decimals_to_float(pd.DataFrame(rows, columns=columns))