"""
Rol Permissions Routes

Endpoints para gestión de permisos de roles.
"""

from fastapi import APIRouter, Depends
from uuid import UUID

from api.responses import StandardResponse, PaginatedEntity
from api.dependencies import get_rol_permissions_service
from services.rol_permissions.rol_permissions_service import RolPermissionsService
from services.rol_permissions.rol_permissions_input import CreateRolPermissionsInput, UpdateRolPermissionsInput, ReadRolPermissionsInput
from domain.query.query_filter import QueryFilter

router = APIRouter(prefix="/api/rol-permissions", tags=["Rol Permissions"])


@router.post("", response_model=StandardResponse[ReadRolPermissionsInput])
async def create_rol_permissions(
    input: CreateRolPermissionsInput,
    service: RolPermissionsService = Depends(get_rol_permissions_service)
):
    """Crear una nueva relación rol-permiso"""
    pass


@router.get("", response_model=StandardResponse[PaginatedEntity[ReadRolPermissionsInput]])
async def list_rol_permissions(
    query: QueryFilter = Depends(),
    service: RolPermissionsService = Depends(get_rol_permissions_service)
):
    """Listar relaciones rol-permiso con filtros y paginación"""
    pass


@router.put("", response_model=StandardResponse[ReadRolPermissionsInput])
async def update_rol_permissions(
    id: UUID,
    input: UpdateRolPermissionsInput,
    service: RolPermissionsService = Depends(get_rol_permissions_service)
):
    """Actualizar una relación rol-permiso existente"""
    pass


@router.delete("", response_model=StandardResponse[dict])
async def delete_rol_permissions(
    id: UUID,
    service: RolPermissionsService = Depends(get_rol_permissions_service)
):
    """Eliminar una relación rol-permiso"""
    pass
