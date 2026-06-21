"""CRUD operations for learning progress and weak topic tracking."""

from sqlalchemy.ext.asyncio import AsyncSession


async def update_progress(
    session: AsyncSession,
    book_id: int,
    chapter_id: int,
    completed: bool,
) -> None:
    """Create or update a learning progress record."""
    raise NotImplementedError


async def get_weak_topics(
    session: AsyncSession,
    book_id: int,
) -> list:
    """Return weak topics for a given book."""
    raise NotImplementedError


async def get_user_progress(
    session: AsyncSession,
    book_id: int,
) -> list:
    """Return all progress records for a given book."""
    raise NotImplementedError
