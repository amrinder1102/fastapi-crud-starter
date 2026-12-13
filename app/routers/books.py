# app/routers/books.py
import psycopg
from fastapi import APIRouter, Depends, HTTPException

from app.db import get_conn
from app.models import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["books"])

COLUMNS = "id, title, author, pages, is_available"


# READ ALL (with an optional query parameter: /books?available_only=true)
@router.get("", response_model=list[BookRead])
def get_books(available_only: bool = False, conn: psycopg.Connection = Depends(get_conn)):
    sql = f"SELECT {COLUMNS} FROM books"
    if available_only:
        sql += " WHERE is_available = TRUE"
    sql += " ORDER BY id"
    return conn.execute(sql).fetchall()


# READ ONE (using a path parameter: /books/1)
@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int, conn: psycopg.Connection = Depends(get_conn)):
    book = conn.execute(f"SELECT {COLUMNS} FROM books WHERE id = %s", (book_id,)).fetchone()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


# CREATE (using a JSON request body validated by BookCreate)
@router.post("", response_model=BookRead, status_code=201)
def create_book(new_book: BookCreate, conn: psycopg.Connection = Depends(get_conn)):
    book = conn.execute(
        f"""
        INSERT INTO books (title, author, pages, is_available)
        VALUES (%s, %s, %s, %s)
        RETURNING {COLUMNS}
        """,
        (new_book.title, new_book.author, new_book.pages, new_book.is_available),
    ).fetchone()
    conn.commit()
    return book


# UPDATE (partial: only the fields the client sends are changed)
@router.patch("/{book_id}", response_model=BookRead)
def update_book(book_id: int, updates: BookUpdate, conn: psycopg.Connection = Depends(get_conn)):
    current = conn.execute(f"SELECT {COLUMNS} FROM books WHERE id = %s", (book_id,)).fetchone()
    if current is None:
        raise HTTPException(status_code=404, detail="Book not found")

    # exclude_unset: ignore fields the client didn't send
    # exclude_none: a null value means "no change" rather than storing None
    changes = updates.model_dump(exclude_unset=True, exclude_none=True)
    new_values = {**current, **changes}

    book = conn.execute(
        f"""
        UPDATE books
        SET title = %s, author = %s, pages = %s, is_available = %s
        WHERE id = %s
        RETURNING {COLUMNS}
        """,
        (new_values["title"], new_values["author"], new_values["pages"], new_values["is_available"], book_id),
    ).fetchone()
    conn.commit()
    return book


# DELETE
@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int, conn: psycopg.Connection = Depends(get_conn)):
    deleted = conn.execute("DELETE FROM books WHERE id = %s RETURNING id", (book_id,)).fetchone()
    if deleted is None:
        raise HTTPException(status_code=404, detail="Book not found")
    conn.commit()
