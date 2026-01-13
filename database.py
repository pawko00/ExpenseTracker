"""
Moduł zarządzania bazą danych SQLite z SQLAlchemy (asynchronicznie).
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

DATABASE_URL: str = "sqlite+aiosqlite:///./expenses.db"

engine = create_async_engine(
    DATABASE_URL,
    echo=True,
    future=True
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False
)

Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Generator dostarczający sesję bazy danych.
    
    Yields:
        AsyncSession: Sesja bazy danych do wykonywania operacji.
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db() -> None:
    """
    Inicjalizuje bazę danych, tworząc wszystkie tabele.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
