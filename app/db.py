# app/db.py
import os
from collections.abc import Iterator

import psycopg
from psycopg.rows import dict_row

# Docker sets this to the "db" service. Locally it points at the Postgres port
# published by docker compose.
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://bookstore:bookstore@localhost:5433/bookstore",
)


def get_conn() -> Iterator[psycopg.Connection]:
    """Dependency: one database connection per request, closed afterwards."""
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        yield conn
