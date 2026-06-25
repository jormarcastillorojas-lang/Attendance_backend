"""
AttendanceSession - Entidad de Sesión de Asistencia

Representa una sesión de asistencia de un classroom.
"""

from dataclasses import dataclass
from uuid import UUID

from domain.entities.entity import Entity
from models.enums import SessionStatus


@dataclass
class AttendanceSession(Entity):
    """
    Entidad AttendanceSession

    Representa una sesión de asistencia de un classroom específico.

    Attributes:
        id: Identificador único de la sesión
        session_date: Fecha de la sesión (timestamp epoch time)
        status: Estado de la sesión (open, finished)
        start_time: Hora de inicio (timestamp epoch time)
        end_time: Hora de fin (timestamp epoch time)
        classroom_id: ID del classroom
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """
    id: UUID
    session_date: int
    status: SessionStatus
    start_time: int
    end_time: int
    classroom_id: UUID
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
