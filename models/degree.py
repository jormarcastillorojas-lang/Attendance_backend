"""
Degree - Entidad de Título Académico

Representa un título académico.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class Degree(Entity):
    """
    Entidad Degree

    Representa un título académico que puede ser asignado a profesores.

    Attributes:
        id: Identificador único del título
        name: Nombre del título académico
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
    """

    id: UUID
    name: str
    created_at: int
    updated_at: int
