"""CRUD operations for books and chapters."""

from sqlalchemy.ext.asyncio import AsyncSession


async def create_book(
    session: AsyncSession,
    title: str,
    author: str | None = None,
) -> None:
    """Persist a new book record."""
    raise NotImplementedError


async def get_book(session: AsyncSession, book_id: int) -> None:
    """Fetch a single book by primary key."""
    raise NotImplementedError


async def list_books(session: AsyncSession) -> list:
    """Return all book records."""
    raise NotImplementedError


async def update_book_status(
    session: AsyncSession,
    book_id: int,
    status: str,
) -> None:
    """Update the processing status of a book."""
    raise NotImplementedError
