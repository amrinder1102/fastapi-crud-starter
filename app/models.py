# app/models.py
from pydantic import BaseModel, Field


class BookBase(BaseModel):
    """Fields shared by every book schema."""

    title: str = Field(..., min_length=1, examples=["The Pragmatic Programmer"])
    author: str = Field(..., min_length=1, examples=["Andrew Hunt"])
    pages: int = Field(..., gt=0, description="Must be greater than 0")
    is_available: bool = True


class BookCreate(BookBase):
    """Request body for POST /books. The server assigns the id."""


class BookUpdate(BaseModel):
    """Request body for PATCH /books/{id}. Every field is optional."""

    title: str | None = Field(None, min_length=1)
    author: str | None = Field(None, min_length=1)
    pages: int | None = Field(None, gt=0)
    is_available: bool | None = None


class BookRead(BookBase):
    """Response body. Always includes the id."""

    id: int
