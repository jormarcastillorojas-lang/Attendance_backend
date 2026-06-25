"""
Base - Clase base declarativa de SQLAlchemy

Define la clase base para todos los modelos ORM.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Clase base declarativa para todos los modelos SQLAlchemy

    Todos los modelos ORM (tablas) deben heredar de esta clase.
    """
