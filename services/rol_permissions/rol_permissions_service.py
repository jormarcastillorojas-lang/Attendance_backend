import uuid
from typing import List

from domain.repositories.repository import Repository
from models.rol_permissions import RolPermissions
from services.rol_permissions.rol_permissions_input import CreateRolPermissionsInput

class RolPermissionsService:
    def __init__(self, repository: Repository[RolPermissions]):
        self.repository = repository
    
    async def assign_permission_to_rol(self, input_data: CreateRolPermissionsInput) -> RolPermissions:
        """
        Asigna un permiso a un rol validando que no exista ya la relación.
        """
        pass
    async def list_permissions_of_rol(self, rol_id: uuid.UUID) -> List[RolPermissions]:
        """Lista todos los permisos asociados a un rol específico."""
        pass
    async def remove_permission_by_id(self, association_id: uuid.UUID) -> bool:
        """Elimina una asociación por su ID único."""
        pass
    async def remove_by_ids(self, rol_id: uuid.UUID, permission_id: uuid.UUID) -> bool:
        """Revoca un permiso buscando por la combinación de Rol y Permiso."""
        pass
