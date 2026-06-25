"""
ClassroomTable - Modelo SQLAlchemy para la tabla classroom
"""

import enum
from sqlalchemy import Column, BigInteger, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class ClassroomStatusEnum(str, enum.Enum):
    """Enum para el estado del classroom"""
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"


class ClassroomTable(Base):
    """Modelo ORM para la tabla classroom"""

    __tablename__ = "classroom"

    id = Column(UUID(as_uuid=True), primary_key=True)
    teacher_id = Column(UUID(as_uuid=True), ForeignKey("teacher_profile.id"), nullable=False)
    course_class_id = Column(UUID(as_uuid=True), ForeignKey("course_class.id"), nullable=False)
    status = Column(Enum(ClassroomStatusEnum, name="classroom_status", create_type=False), nullable=False, default=ClassroomStatusEnum.ACTIVE)
    finished = Column(BigInteger, nullable=True)
    start_date = Column(BigInteger, nullable=False)
    end_date = Column(BigInteger, nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
