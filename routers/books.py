# routers/books.py
from fastapi import APIRouter, HTTPException

from models import Book, BookCreate

router = APIRouter(prefix="/books", tags=["books"])

# In-memory storage (resets when the server restarts)
books_db: list[Book] = [
    Book(
        id=1,
        title="Clean Code",
        author="Robert C. Martin",
        pages=464,
        is_available=True,
    ),
    Book(
        id=2,
        title="Designing Data-Intensive Applications",
        author="Martin Kleppmann",
        pages=616,
        is_available=False,
    ),
]


# READ ALL (with an optional query parameter: /books?available_only=true)
@router.get("", response_model=list[Book])
def get_books(available_only: bool = False):
    if available_only:
        return [book for book in books_db if book.is_available]
    return books_db


# READ ONE (using a path parameter: /books/1)
@router.get("/{book_id}", response_model=Book)
def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


# CREATE (using a JSON request body validated by BookCreate)
@router.post("", response_model=Book, status_code=201)
def create_book(new_book: BookCreate):
    next_id = max([b.id for b in books_db], default=0) + 1
    book = Book(id=next_id, **new_book.model_dump())
    books_db.append(book)
    return book


# DELETE
@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            books_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Book not found")
