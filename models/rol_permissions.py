"""
RolPermissions - Entidad de Relación Rol-Permisos

Representa la relación entre un rol y sus permisos.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class RolPermissions(Entity):
    """
    Entidad RolPermissions

    Representa la asignación de un permiso a un rol.

    Attributes:
        id: Identificador único de la relación
        rol_id: ID del rol
        permissions_id: ID del permiso
    """

    id: UUID
    rol_id: UUID
    permissions_id: UUID
