"""
SessionDelegationTable - Modelo SQLAlchemy para la tabla session_delegations
"""

from sqlalchemy import Column, String, BigInteger, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base
import enum


class DelegationStatusEnum(str, enum.Enum):
    """Enum para el estado de la delegación"""
    PENDING = "PENDING"
    USED = "USED"
    EXPIRED = "EXPIRED"


class SessionDelegationTable(Base):
    """Modelo ORM para la tabla session_delegations"""

    __tablename__ = "session_delegations"

    id = Column(UUID(as_uuid=True), primary_key=True)
    auth_token = Column(String(128), nullable=False, unique=True)
    status = Column(Enum(DelegationStatusEnum, name="delegation_status", create_type=False), nullable=False, default=DelegationStatusEnum.PENDING)
    attendance_session_id = Column(UUID(as_uuid=True), ForeignKey("attendance_session.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
