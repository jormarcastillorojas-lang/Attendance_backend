"""
Schedule - Entidad de Horario

Representa el horario de un classroom.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class Schedule(Entity):
    """
    Entidad Schedule

    Representa el horario de un classroom.

    Attributes:
        id: Identificador único del horario
        day_of_week: Día de la semana
        start_time: Hora de inicio (como string time)
        end_time: Hora de fin (como string time)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        classroom_id: ID del classroom
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    day_of_week: str
    start_time: str
    end_time: str
    created_at: int
    updated_at: int
    classroom_id: UUID
    created_by: UUID
    updated_by: UUID
