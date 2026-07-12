"""
Unit of Work pattern for database operations.

Groups all repositories under a single shared session so that:
- Routes and services don't manually instantiate repositories.
- Multiple repo calls share the same session/transaction.

Provides two static context managers mirroring Node.js ORM conventions:

    # Single operation — auto-commits
    async with UnitOfWork.session() as uow:
        await uow.books.update_book_status(book_id, "completed")

    # Atomic transaction — multiple operations, all-or-nothing
    async with UnitOfWork.transaction() as uow:
        await uow.books.save_chapters(book_id, sections)
        await uow.books.update_book_status(book_id, "completed")
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.postgres import db
from app.db.repositories.book_repository import BookRepository


class UnitOfWork:
    """
    Encapsulates a database session and exposes repositories.

    New repositories should be added here as the application grows::

        self.users = UserRepository(session)
        self.quizzes = QuizRepository(session)
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.books = BookRepository(session)

    # ------------------------------------------------------------------
    # Context managers — used in Celery tasks and standalone scripts
    # ------------------------------------------------------------------

    @staticmethod
    @asynccontextmanager
    async def start_session() -> AsyncGenerator[UnitOfWork, None]:
        """Auto-commit session for single operations."""
        async with db.session() as session:
            yield UnitOfWork(session)

    @staticmethod
    @asynccontextmanager
    async def start_transaction() -> AsyncGenerator[UnitOfWork, None]:
        """Atomic transaction for multiple operations."""
        async with db.transaction() as session:
            yield UnitOfWork(session)


# --------------------------------------------------------------------------
# FastAPI dependency
# --------------------------------------------------------------------------

async def get_uow() -> AsyncGenerator[UnitOfWork, None]:
    """FastAPI dependency — provides a UnitOfWork with auto-commit session."""
    async with UnitOfWork.start_session() as uow:
        yield uow
