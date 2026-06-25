"""
Engine - Gestión del motor de base de datos SQLAlchemy

Maneja la creación y configuración del motor async de SQLAlchemy.
"""

from typing import Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine


_engine: Optional[AsyncEngine] = None


def init_engine(
    database_url: str,
    echo: bool = False,
    pool_size: int = 20,
    max_overflow: int = 10
) -> AsyncEngine:
    """
    Inicializa el motor async de SQLAlchemy

    Args:
        database_url: URL de conexión a la base de datos
        echo: Si True, imprime las queries SQL
        pool_size: Tamaño del pool de conexiones
        max_overflow: Conexiones adicionales permitidas

    Returns:
        Motor async de SQLAlchemy
    """
    global _engine

    _engine = create_async_engine(
        database_url,
        echo=echo,
        pool_size=pool_size,
        max_overflow=max_overflow,
        pool_pre_ping=True,
    )

    return _engine


def get_engine() -> AsyncEngine:
    """
    Obtiene el motor async de SQLAlchemy

    Returns:
        Motor async de SQLAlchemy

    Raises:
        RuntimeError: Si el motor no ha sido inicializado
    """
    if _engine is None:
        raise RuntimeError("Database engine not initialized. Call init_engine() first.")

    return _engine


async def dispose_engine() -> None:
    """
    Cierra el motor y libera recursos
    """
    global _engine

    if _engine is not None:
        await _engine.dispose()
        _engine = None
