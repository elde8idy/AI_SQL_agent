"""Load data/seed.sql into the Postgres database named in DATABASE_URL.

Run it from the project folder, after Postgres is running and the database
exists:

    python data/load_data.py

It drops and recreates the four tables, so run it on a fresh database, or when
you want to start over.
"""

import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv

load_dotenv()

dsn = os.environ.get("DATABASE_URL")
if not dsn:
    sys.exit(
        "Set DATABASE_URL in .env first, for example:\n"
        "  DATABASE_URL=postgresql://postgres:YOURPASSWORD@localhost:5432/company"
    )

seed_path = Path(__file__).with_name("seed.sql")
if not seed_path.exists():
    sys.exit(f"Could not find {seed_path}. Keep load_data.py next to seed.sql.")

# seed.sql ends every statement with a semicolon at the end of a line, and no
# value contains a semicolon, so splitting on that is safe.
statements = []
buffer = []
for line in seed_path.read_text(encoding="utf-8").splitlines():
    stripped = line.strip()
    if not stripped or stripped.startswith("--"):
        continue
    buffer.append(line)
    if stripped.endswith(";"):
        statements.append("\n".join(buffer))
        buffer = []

print(f"Running {len(statements)} statements from {seed_path.name} ...")

with psycopg.connect(dsn) as conn:
    with conn.cursor() as cur:
        for number, statement in enumerate(statements, start=1):
            try:
                cur.execute(statement)
            except psycopg.Error as exc:
                first_line = statement.splitlines()[0][:90]
                sys.exit(f"Statement {number} failed ({first_line} ...): {exc}")
    conn.commit()

    print("Loaded. Row counts:")
    with conn.cursor() as cur:
        for table in ("customers", "products", "orders", "order_items"):
            cur.execute(f"select count(*) from {table}")
            print(f"  {table:<12} {cur.fetchone()[0]:>6}")

    with conn.cursor() as cur:
        cur.execute(
            """
            select sum(oi.quantity * oi.unit_price)
            from order_items oi
            join orders o on o.id = oi.order_id
            where o.status = 'paid'
              and o.ordered_at between '2026-07-01' and '2026-09-30'
            """
        )
        q3 = cur.fetchone()[0]
    print(f"\nPaid revenue in Q3 2026: {q3:,.2f} EGP")
    print("If that number is about 5,899,424, the data is loaded correctly.")
