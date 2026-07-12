"""
SQLAlchemy async engine, session factory, and Database manager for PostgreSQL.

Provides two session modes:

1. ``db.session()``      — auto-commit on success, auto-rollback on error.
                           Each repo call gets its work flushed and committed
                           automatically when the context block exits.

2. ``db.transaction()``  — explicit atomic boundary via ``session.begin()``.
                           Multiple repo calls within the block are guaranteed
                           to commit or rollback together.  Manual ``commit()``
                           inside the block is NOT allowed.

Repository methods should use ``flush()`` instead of ``commit()`` so they
work transparently in both modes.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import settings


class Database:
    """
    Central database manager.

    Usage in FastAPI routes (via dependency injection)::

        async def get_session():
            async with db.session() as session:
                yield session

    Usage in Celery tasks or services needing atomicity::

        async with db.transaction() as session:
            repo = BookRepository(session)
            book = await repo.create_book(...)
            await repo.save_chapters(book.id, sections)
            # everything commits here — or rolls back on exception
    """

    def __init__(self) -> None:
        self.engine = None
        self._session_factory: async_sessionmaker[AsyncSession] | None = None

    async def init(self) -> None:
        """Create the async engine and session factory from settings."""
        database_url = (
            f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
            f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
        )
        self.engine = create_async_engine(database_url, echo=False)
        self._session_factory = async_sessionmaker(
            bind=self.engine,
            expire_on_commit=False,
        )

        # Automatically create tables if they do not exist
        from app.db.models import Base

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    def _ensure_initialized(self) -> None:
        if self._session_factory is None:
            raise RuntimeError(
                "Database not initialized. Call 'await db.init()' first."
            )

    @asynccontextmanager
    async def session(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Auto-commit session for single operations.

        The session commits when the block exits normally and rolls back
        on any exception.  Repository methods may call ``flush()`` inside
        this block; commit is handled automatically at the end.
        """
        self._ensure_initialized()
        async with self._session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    @asynccontextmanager
    async def transaction(self) -> AsyncGenerator[AsyncSession, None]:
        """
        Atomic transaction for multiple operations.

        All operations within the block are grouped into one database
        transaction.  ``session.begin()`` handles commit on success and
        rollback on error.  Do NOT call ``session.commit()`` manually
        inside this block.
        """
        self._ensure_initialized()
        async with self._session_factory() as session:
            async with session.begin():
                yield session


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
db = Database()


async def init_postgres() -> None:
    """Called during FastAPI lifespan startup."""
    await db.init()


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency — provides an auto-commit session per request."""
    async with db.session() as session:
        yield session
