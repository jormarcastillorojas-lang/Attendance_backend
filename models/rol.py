"""
Rol - Entidad de Rol

Representa un rol de usuario en el sistema.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class Rol(Entity):
    """
    Entidad Rol

    Representa un rol que puede ser asignado a usuarios.

    Attributes:
        id: Identificador único del rol
        name: Nombre del rol (ej: "admin", "teacher", "student")
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
    """

    id: UUID
    name: str
    created_at: int
    updated_at: int
