# models.py
from pydantic import BaseModel, Field


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, examples=["The Pragmatic Programmer"])
    author: str = Field(..., min_length=1, examples=["Andrew Hunt"])
    pages: int = Field(..., gt=0, description="Must be greater than 0")
    is_available: bool = True


class Book(BookCreate):
    id: int
