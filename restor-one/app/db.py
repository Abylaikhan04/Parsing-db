from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings


def _normalize_db_url(url: str) -> str:
    # Allow both psycopg and asyncpg styles in env, but we run async engine.
    # If user sets postgresql+psycopg://..., rewrite to postgresql+asyncpg://...
    if url.startswith("postgresql+psycopg://"):
        return url.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


def _get_database_url() -> str | None:
    if not settings.database_url:
        return None
    return _normalize_db_url(settings.database_url)


DATABASE_URL = _get_database_url()

engine: AsyncEngine | None = (
    create_async_engine(DATABASE_URL, echo=False, pool_pre_ping=True) if DATABASE_URL else None
)
SessionLocal: async_sessionmaker[AsyncSession] | None = (
    async_sessionmaker(engine, expire_on_commit=False) if engine else None
)


async def ping_db() -> None:
    """Step 2: verify database connectivity on startup."""
    if not engine:
        raise RuntimeError("DATABASE_URL is not set")
    async with engine.connect() as conn:
        await conn.execute(text("SELECT 1"))


async def get_session() -> AsyncSession:
    if not SessionLocal:
        raise RuntimeError("DATABASE_URL is not set")
    async with SessionLocal() as session:
        yield session
