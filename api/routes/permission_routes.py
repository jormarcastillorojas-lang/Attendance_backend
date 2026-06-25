"""
Permission Routes

Endpoints para gestión de permisos.
"""

from fastapi import APIRouter, Depends
from uuid import UUID

from api.responses import StandardResponse, PaginatedEntity
from api.dependencies import get_permission_service
from services.permission.permission_service import PermissionService
from services.permission.permission_input import CreatePermissionInput, UpdatePermissionInput, ReadPermissionInput
from domain.query.query_filter import QueryFilter

router = APIRouter(prefix="/api/permissions", tags=["Permissions"])


@router.post("", response_model=StandardResponse[ReadPermissionInput])
async def create_permission(
    input: CreatePermissionInput,
    service: PermissionService = Depends(get_permission_service)
):
    """Crear un nuevo permiso"""
    pass


@router.get("", response_model=StandardResponse[PaginatedEntity[ReadPermissionInput]])
async def list_permissions(
    query: QueryFilter = Depends(),
    service: PermissionService = Depends(get_permission_service)
):
    """Listar permisos con filtros y paginación"""
    pass


@router.put("", response_model=StandardResponse[ReadPermissionInput])
async def update_permission(
    id: UUID,
    input: UpdatePermissionInput,
    service: PermissionService = Depends(get_permission_service)
):
    """Actualizar un permiso existente"""
    pass


@router.delete("", response_model=StandardResponse[dict])
async def delete_permission(
    id: UUID,
    service: PermissionService = Depends(get_permission_service)
):
    """Eliminar un permiso"""
    pass
