"""CRUD operations for quiz attempts and scores."""

from sqlalchemy.ext.asyncio import AsyncSession


async def save_quiz_attempt(
    session: AsyncSession,
    book_id: int,
    chapter_id: int | None,
    topic: str | None,
    score: float,
) -> None:
    """Persist a new quiz attempt record."""
    raise NotImplementedError


async def get_attempts_by_chapter(
    session: AsyncSession,
    chapter_id: int,
) -> list:
    """Return all quiz attempts for a given chapter."""
    raise NotImplementedError


async def get_scores_by_topic(
    session: AsyncSession,
    book_id: int,
) -> list:
    """Return aggregated scores grouped by topic for a book."""
    raise NotImplementedError
