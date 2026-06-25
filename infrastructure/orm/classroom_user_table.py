"""
ClassroomUserTable - Modelo SQLAlchemy para la tabla classroom_user
"""

from sqlalchemy import Column, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class ClassroomUserTable(Base):
    """Modelo ORM para la tabla classroom_user"""

    __tablename__ = "classroom_user"

    id = Column(UUID(as_uuid=True), primary_key=True)
    student_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    classroom_id = Column(UUID(as_uuid=True), ForeignKey("classroom.id"), nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
