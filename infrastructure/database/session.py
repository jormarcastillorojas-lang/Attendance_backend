"""
Session - Gestión de sesiones de base de datos

Maneja la creación de sesiones async y dependency injection para FastAPI.
"""

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from infrastructure.database.engine import get_engine


# Session factory
AsyncSessionLocal: Optional[async_sessionmaker[AsyncSession]] = None


def init_session_factory() -> None:
    """
    Inicializa el factory de sesiones async

    Debe llamarse después de init_engine()
    """
    global AsyncSessionLocal

    engine = get_engine()

    AsyncSessionLocal = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency de FastAPI para obtener una sesión de base de datos

    Yields:
        Sesión async de SQLAlchemy

    Example:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            # usar db aquí
            pass
    """
    if AsyncSessionLocal is None:
        raise RuntimeError("Session factory not initialized. Call init_session_factory() first.")

    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
