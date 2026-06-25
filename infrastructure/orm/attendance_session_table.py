"""
AttendanceSessionTable - Modelo SQLAlchemy para la tabla attendance_session
"""

from sqlalchemy import Column, BigInteger, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base
import enum


class SessionStatusEnum(str, enum.Enum):
    """Enum para el estado de la sesión"""
    OPEN = "OPEN"
    FINISHED = "FINISHED"


class AttendanceSessionTable(Base):
    """Modelo ORM para la tabla attendance_session"""

    __tablename__ = "attendance_session"

    id = Column(UUID(as_uuid=True), primary_key=True)
    session_date = Column(BigInteger, nullable=False)
    status = Column(Enum(SessionStatusEnum, name="session_status", create_type=False), nullable=False, default=SessionStatusEnum.OPEN)
    start_time = Column(BigInteger, nullable=False)
    end_time = Column(BigInteger, nullable=False)
    classroom_id = Column(UUID(as_uuid=True), ForeignKey("classroom.id"), nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
