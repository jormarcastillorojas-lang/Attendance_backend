"""
Classroom - Entidad de Aula/Clase

Representa un aula o clase en el sistema.
"""

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from domain.entities.entity import Entity
from models.enums import ClassroomStatus


@dataclass
class Classroom(Entity):
    """
    Entidad Classroom

    Representa un aula o clase con su información básica.

    Attributes:
        id: Identificador único del classroom
        teacher_id: ID del profesor asignado
        course_class_id: ID del curso/materia
        status: Estado del classroom (Active, Completed)
        finished: Timestamp de finalización (epoch time, nullable)
        start_date: Fecha de inicio (timestamp epoch time)
        end_date: Fecha de fin (timestamp epoch time)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    teacher_id: UUID
    course_class_id: UUID
    status: ClassroomStatus
    finished: Optional[int]
    start_date: int
    end_date: int
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
