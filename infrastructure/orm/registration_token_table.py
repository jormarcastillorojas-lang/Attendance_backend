"""
RegistrationTokenTable - Modelo SQLAlchemy para la tabla registration_tokens
"""

from sqlalchemy import Column, String, BigInteger, Enum, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base
import enum


class TokenStatusEnum(str, enum.Enum):
    """Enum para el estado del token"""
    UNUSED = "UNUSED"
    USED = "USED"
    EXPIRED = "EXPIRED"


class RegistrationTokenTable(Base):
    """Modelo ORM para la tabla registration_tokens"""

    __tablename__ = "registration_tokens"

    id = Column(UUID(as_uuid=True), primary_key=True)
    token_value = Column(String(128), nullable=False, unique=True)
    id_number = Column(String(30), nullable=False)
    status = Column(Enum(TokenStatusEnum, name="token_status", create_type=False), nullable=False, default=TokenStatusEnum.UNUSED)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
    expires_at = Column(BigInteger, nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=True)
    created_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    updated_by = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
