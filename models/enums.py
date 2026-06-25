"""
Enums - Enumeraciones compartidas del dominio

Define los estados y tipos usados en las entidades.
"""

from enum import Enum


class ClassroomStatus(str, Enum):
    """
    Estados posibles de un classroom (aula/clase)
    """
    ACTIVE = "ACTIVE"
    COMPLETED = "COMPLETED"


class AttendanceStatus(str, Enum):
    """
    Estados posibles de asistencia
    """
    PRESENT = "PRESENT"
    ABSENTEE = "ABSENTEE"
    JUSTIFIED = "JUSTIFIED"


class SessionStatus(str, Enum):
    """
    Estados posibles de una sesión de asistencia
    """
    OPEN = "OPEN"
    FINISHED = "FINISHED"


class TokenStatus(str, Enum):
    """
    Estados posibles de un token de registro
    """
    UNUSED = "UNUSED"
    USED = "USED"
    EXPIRED = "EXPIRED"


class DelegationStatus(str, Enum):
    """
    Estados posibles de una delegación de sesión
    """
    PENDING = "PENDING"
    USED = "USED"
    EXPIRED = "EXPIRED"
