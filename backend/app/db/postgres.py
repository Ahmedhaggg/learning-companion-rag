"""SQLAlchemy async engine and session factory for PostgreSQL."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

engine = None  # Initialized at startup
async_session_factory = None  # Initialized at startup


async def init_postgres() -> None:
    """Create the async engine and session factory from settings."""
    raise NotImplementedError


async def get_session() -> AsyncSession:
    """FastAPI dependency that yields a database session."""
    raise NotImplementedError
