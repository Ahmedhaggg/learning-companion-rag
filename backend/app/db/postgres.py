"""SQLAlchemy async engine and session factory for PostgreSQL."""

from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from app.core.config import settings

engine = None  # Initialized at startup
async_session_factory = None  # Initialized at startup


async def init_postgres() -> None:
    """Create the async engine and session factory from settings."""
    global engine, async_session_factory
    database_url = (
        f"postgresql+asyncpg://{settings.POSTGRES_USER}:{settings.POSTGRES_PASSWORD}"
        f"@{settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}"
    )
    engine = create_async_engine(database_url, echo=False)
    async_session_factory = async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )
    
    # Automatically create tables if they do not exist
    from app.db.models import Base
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)



async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a database session."""
    if async_session_factory is None:
        raise RuntimeError("Database connection not initialized. Call init_postgres() first.")
    
    async with async_session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise

