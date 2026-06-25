"""
Permissions - Entidad de Permisos

Representa un permiso en el sistema.
"""

from dataclasses import dataclass
from uuid import UUID

from domain.entities.entity import Entity


@dataclass
class Permission(Entity):
    """
    Entidad Permissions

    Representa un permiso que puede ser asignado a roles.

    Attributes:
        id: Identificador único del permiso
        name: Nombre del permiso
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
    """

    id: UUID
    name: str
    created_at: int
    updated_at: int
