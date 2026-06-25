"""
RolPermissionsTable - Modelo SQLAlchemy para la tabla rol_permissions
"""

from sqlalchemy import Column, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class RolPermissionsTable(Base):
    """Modelo ORM para la tabla rol_permissions"""

    __tablename__ = "rol_permissions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    rol_id = Column(UUID(as_uuid=True), ForeignKey("rol.id"), nullable=False)
    permissions_id = Column(UUID(as_uuid=True), ForeignKey("permissions.id"), nullable=False)
