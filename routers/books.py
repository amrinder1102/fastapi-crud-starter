# routers/books.py
from fastapi import APIRouter, HTTPException

from models import BookCreate, BookRead, BookUpdate

router = APIRouter(prefix="/books", tags=["books"])

# In-memory storage (resets when the server restarts)
books_db: list[BookRead] = [
    BookRead(
        id=1,
        title="Clean Code",
        author="Robert C. Martin",
        pages=464,
        is_available=True,
    ),
    BookRead(
        id=2,
        title="Designing Data-Intensive Applications",
        author="Martin Kleppmann",
        pages=616,
        is_available=False,
    ),
]


# READ ALL (with an optional query parameter: /books?available_only=true)
@router.get("", response_model=list[BookRead])
def get_books(available_only: bool = False):
    if available_only:
        return [book for book in books_db if book.is_available]
    return books_db


# READ ONE (using a path parameter: /books/1)
@router.get("/{book_id}", response_model=BookRead)
def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


# CREATE (using a JSON request body validated by BookCreate)
@router.post("", response_model=BookRead, status_code=201)
def create_book(new_book: BookCreate):
    next_id = max([b.id for b in books_db], default=0) + 1
    book = BookRead(id=next_id, **new_book.model_dump())
    books_db.append(book)
    return book


# UPDATE (partial: only the fields the client sends are changed)
@router.patch("/{book_id}", response_model=BookRead)
def update_book(book_id: int, updates: BookUpdate):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            # exclude_unset: ignore fields the client didn't send
            # exclude_none: a null value means "no change" rather than storing None
            changes = updates.model_dump(exclude_unset=True, exclude_none=True)
            updated = book.model_copy(update=changes)
            books_db[index] = updated
            return updated
    raise HTTPException(status_code=404, detail="Book not found")


# DELETE
@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            books_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Book not found")
