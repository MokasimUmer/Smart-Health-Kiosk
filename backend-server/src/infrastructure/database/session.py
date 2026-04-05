"""
Async database engine & session factory.

Supports two backends via the ``DATABASE_URL`` env var:

* **Development** (default): SQLite + aiosqlite
      sqlite+aiosqlite:///./health_kiosk.db

* **Production**: PostgreSQL + asyncpg
      postgresql+asyncpg://user:pass@host:5432/health_kiosk

The ``get_session`` async generator is the single entry-point used by
FastAPI's dependency-injection system.
"""

from __future__ import annotations

import os
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel

DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    # Default: local SQLite file (zero setup required)
    "sqlite+aiosqlite:///./health_kiosk.db",
)

# SQLite needs connect_args for multi-thread access from FastAPI
_connect_args = (
    {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
)

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    connect_args=_connect_args,
)

async_session_factory = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def init_db() -> None:
    """Create all tables (development convenience — use Alembic in prod)."""
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields a per-request DB session."""
    async with async_session_factory() as session:
        yield session
