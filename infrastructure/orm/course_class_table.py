"""
CourseClassTable - Modelo SQLAlchemy para la tabla course_class
"""

from sqlalchemy import Column, String, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base


class CourseClassTable(Base):
    """Modelo ORM para la tabla course_class"""

    __tablename__ = "course_class"

    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String(100), nullable=False, unique=True)
    created_at = Column(BigInteger, nullable=False)
    updated_at = Column(BigInteger, nullable=False)
