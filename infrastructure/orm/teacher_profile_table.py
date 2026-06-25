"""
TeacherProfileTable - Modelo SQLAlchemy para la tabla teacher_profile
"""

from sqlalchemy import Column, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSON
from infrastructure.orm.base import Base


class TeacherProfileTable(Base):
    """Modelo ORM para la tabla teacher_profile"""

    __tablename__ = "teacher_profile"

    id = Column(UUID(as_uuid=True), primary_key=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    degree_id = Column(UUID(as_uuid=True), ForeignKey("degree.id"), nullable=False)
    specialization = Column(JSON, nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
