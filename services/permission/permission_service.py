import uuid
from typing import List

from domain.repositories.repository import Repository
from models.permissions import Permission
from services.permission.permission_input import (
    CreatePermissionInput,
    UpdatePermissionInput,
)


class PermissionService:
    def __init__(self, repository: Repository[Permission]):
        self.repository = repository

    async def create_permission(self, input_data: CreatePermissionInput) -> Permission:
        """
        Crea un nuevo permiso asegurando que el nombre técnico sea único y normalizado.
        """
        pass
    async def get_permission_by_id(self, permission_id: uuid.UUID) -> Permission:
        """Busca el permiso y valida su existencia."""
        pass
    async def update_permission(self, permission_id: uuid.UUID, input_data: UpdatePermissionInput) -> Permission:
        """
        Actualiza los datos del permiso, validando el nombre si este cambia.
        """
        pass
    async def list_all_permissions(self) -> List[Permission]:
        """Devuelve el catálogo completo de permisos."""
        pass
    async def delete_permission(self, permission_id: uuid.UUID) -> bool:
        """
        Elimina un permiso del sistema.
        Nota: En una fase posterior, aquí deberías verificar que el permiso
        no esté asignado a ningún rol en la tabla 'RolPermissions'.
        """
        pass
