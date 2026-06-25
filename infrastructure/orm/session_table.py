"""
Session Table - Tabla SQLAlchemy para sesiones

Mapeo ORM para la entidad Session.
"""

from sqlalchemy import Column, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from infrastructure.orm.base import Base


class SessionTable(Base):
    """
    Tabla de sesiones de usuario
    
    Almacena las sesiones activas en el sistema.
    """
    __tablename__ = "sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False, index=True)
    session_token = Column(String(255), unique=True, nullable=False, index=True)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
