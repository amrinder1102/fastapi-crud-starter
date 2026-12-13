# scripts/init_db.py
# Creates the books table and adds sample books. Run once before starting the server.
import psycopg

from app.db import DATABASE_URL

CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    pages INTEGER NOT NULL CHECK (pages > 0),
    is_available BOOLEAN NOT NULL DEFAULT TRUE
)
"""

SEED_BOOKS = [
    ("Clean Code", "Robert C. Martin", 464, True),
    ("Designing Data-Intensive Applications", "Martin Kleppmann", 616, False),
]


def init_db() -> None:
    with psycopg.connect(DATABASE_URL) as conn:
        conn.execute(CREATE_TABLE_SQL)
        count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        if count == 0:
            for title, author, pages, is_available in SEED_BOOKS:
                conn.execute(
                    "INSERT INTO books (title, author, pages, is_available) VALUES (%s, %s, %s, %s)",
                    (title, author, pages, is_available),
                )
            print("Seeded sample books.")
        else:
            print("Database already has data; skipping seed.")


if __name__ == "__main__":
    init_db()
