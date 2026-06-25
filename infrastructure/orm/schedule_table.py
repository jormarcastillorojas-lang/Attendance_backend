"""
ScheduleTable - Modelo SQLAlchemy para la tabla schedule
"""

from sqlalchemy import Column, String, BigInteger, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class ScheduleTable(Base):
    """Modelo ORM para la tabla schedule"""

    __tablename__ = "schedule"

    id = Column(UUID(as_uuid=True), primary_key=True)
    day_of_week = Column(String, nullable=False)
    start_time = Column(BigInteger, nullable=False)
    end_time = Column(BigInteger, nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    classroom_id = Column(UUID(as_uuid=True), ForeignKey("classroom.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
