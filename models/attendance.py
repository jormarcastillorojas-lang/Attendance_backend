"""
Attendance - Entidad de Asistencia

Representa el registro de asistencia de un estudiante a una sesión.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity
from models.enums import AttendanceStatus


@dataclass
class Attendance(Entity):
    """
    Entidad Attendance

    Representa el registro de asistencia de un estudiante en una sesión.

    Attributes:
        id: Identificador único del registro de asistencia
        classroom_user_id: ID de la relación estudiante-classroom
        attendance_session_id: ID de la sesión de asistencia
        check_in: Timestamp de registro de entrada (epoch time)
        status: Estado de asistencia (present, absentee, justified)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    classroom_user_id: UUID
    attendance_session_id: UUID
    check_in: int
    status: AttendanceStatus
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
