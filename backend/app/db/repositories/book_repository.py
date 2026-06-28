"""CRUD operations for books and chapters."""

from typing import Annotated
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from datetime import datetime, timezone

from app.db.postgres import get_session
from app.db.models import Book


class BookRepository:
    def __init__(self, session: Annotated[AsyncSession, Depends(get_session)]):
        self.session = session

    async def create_book(
        self,
        title: str,
        author: str | None = None,
        file_url: str | None = None,
    ) -> Book:
        """Persist a new book record."""
        book = Book(
            title=title,
            author=author,
            file_url=file_url,
            status="pending",
            created_at=datetime.now(timezone.utc),
        )
        self.session.add(book)
        await self.session.commit()
        await self.session.refresh(book)
        return book

    async def get_book(self, book_id: int) -> Book | None:
        """Fetch a single book by primary key."""
        result = await self.session.execute(select(Book).where(Book.id == book_id))
        return result.scalars().first()

    async def list_books(self) -> list[Book]:
        """Return all book records."""
        result = await self.session.execute(select(Book))
        return list(result.scalars().all())

    async def update_book_status(
        self,
        book_id: int,
        status: str,
    ) -> Book | None:
        """Update the processing status of a book."""
        result = await self.session.execute(select(Book).where(Book.id == book_id))
        book = result.scalars().first()
        if book:
            book.status = status
            await self.session.commit()
            await self.session.refresh(book)
        return book
