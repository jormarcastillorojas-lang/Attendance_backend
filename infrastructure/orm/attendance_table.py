"""
AttendanceTable - Modelo SQLAlchemy para la tabla attendance
"""

from sqlalchemy import Column, BigInteger, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base
import enum


class AttendanceStatusEnum(str, enum.Enum):
    """Enum para el estado de asistencia"""
    PRESENT = "PRESENT"
    ABSENTEE = "ABSENTEE"
    JUSTIFIED = "JUSTIFIED"


class AttendanceTable(Base):
    """Modelo ORM para la tabla attendance"""

    __tablename__ = "attendance"

    id = Column(UUID(as_uuid=True), primary_key=True)
    classroom_user_id = Column(UUID(as_uuid=True), ForeignKey("classroom_user.id"), nullable=False)
    attendance_session_id = Column(UUID(as_uuid=True), ForeignKey("attendance_session.id"), nullable=False)
    check_in = Column(BigInteger, nullable=False)
    status = Column(Enum(AttendanceStatusEnum, name="attendance_status", create_type=False), nullable=False, default=AttendanceStatusEnum.PRESENT)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
