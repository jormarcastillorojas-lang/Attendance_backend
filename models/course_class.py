"""
CourseClass - Entidad de Curso/Materia

Representa un curso o materia en el sistema.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class CourseClass(Entity):
    """
    Entidad CourseClass

    Representa un curso o materia que puede ser asignado a classrooms.

    Attributes:
        id: Identificador único del curso
        name: Nombre del curso/materia
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
    """

    id: UUID
    name: str
    created_at: int
    updated_at: int
