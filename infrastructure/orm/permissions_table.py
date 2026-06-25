"""
PermissionsTable - Modelo SQLAlchemy para la tabla permissions
"""

from sqlalchemy import Column, String, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class PermissionsTable(Base):
    """Modelo ORM para la tabla permissions"""

    __tablename__ = "permissions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
