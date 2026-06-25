"""
ClassroomUser - Entidad de Relación Estudiante-Classroom

Representa la relación entre un estudiante y un classroom.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class ClassroomUser(Entity):
    """
    Entidad ClassroomUser

    Representa la inscripción de un estudiante en un classroom.

    Attributes:
        id: Identificador único de la relación
        student_id: ID del estudiante
        classroom_id: ID del classroom
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    student_id: UUID
    classroom_id: UUID
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
