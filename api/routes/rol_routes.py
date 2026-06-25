"""
Rol Routes

Endpoints para gestión de roles de usuario.
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_rol_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.rol import Rol
from services.exceptions import ServiceError
from services.rol.rol_input import CreateRolInput, UpdateRolInput
from services.rol.rol_service import RolService

router = APIRouter(prefix="/api/roles", tags=["Roles"])


@router.post("", response_model=StandardResponse[Rol])
async def create_rol(
    input: CreateRolInput,
    service: RolService = Depends(get_rol_service)
):
    """
    Crear un nuevo rol
    
    Args:
        input: Datos del rol a crear
        service: Servicio de roles (inyectado)
        
    Returns:
        StandardResponse con el rol creado
        
    Raises:
        ServiceError: Si el nombre ya existe (ROL_NAME_ALREADY_EXISTS)
    """
    try:
        rol = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=rol
        )
    except ServiceError as e:
        return StandardResponse(
            success=False,
            data=None,
            error=ErrorData(
                error=e.code,
                detail=e.message,
                code=e.code,
                message=e.message
            )
        )


@router.get("", response_model=StandardResponse[PaginatedEntity[Rol]])
async def get_roles(
    query: QueryFilter,
    service: RolService = Depends(get_rol_service)
):
    """
    Listar roles con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de roles (inyectado)
        
    Returns:
        StandardResponse con lista paginada de roles
        
    Example:
        GET /api/roles?limit=50&offset=0
    """
    try:
        # Obtener roles y total
        roles, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=roles,
            page=page,
            page_size=limit,
            total=total,
            total_pages=total_pages
        )
        
        return StandardResponse(
            success=True,
            data=paginated
        )
    except ServiceError as e:
        return StandardResponse(
            success=False,
            data=None,
            error=ErrorData(
                error=e.code,
                detail=e.message,
                code=e.code,
                message=e.message
            )
        )


@router.put("/{id}", response_model=StandardResponse[Rol])
async def update_rol(
    id: UUID,
    input: UpdateRolInput,
    service: RolService = Depends(get_rol_service)
):
    """
    Actualizar un rol existente
    
    Args:
        id: ID del rol a actualizar
        input: Nuevos datos del rol
        service: Servicio de roles (inyectado)
        
    Returns:
        StandardResponse con el rol actualizado
        
    Raises:
        ServiceError: Si no existe (ROL_NOT_FOUND) o nombre duplicado (ROL_NAME_ALREADY_EXISTS)
    """
    try:
        rol = await service.update(id, input)
        
        return StandardResponse(
            success=True,
            data=rol
        )
    except ServiceError as e:
        return StandardResponse(
            success=False,
            data=None,
            error=ErrorData(
                error=e.code,
                detail=e.message,
                code=e.code,
                message=e.message
            )
        )


@router.delete("/{id}", response_model=StandardResponse[dict])
async def delete_rol(
    id: UUID,
    service: RolService = Depends(get_rol_service)
):
    """
    Eliminar un rol
    
    Args:
        id: ID del rol a eliminar
        service: Servicio de roles (inyectado)
        
    Returns:
        StandardResponse con resultado de la eliminación
        
    Note:
        Si el rol tiene usuarios asociados, la BD lanzará error de integridad
    """
    try:
        deleted = await service.delete(id)
        
        if deleted:
            return StandardResponse(
                success=True,
                data={"message": "Rol eliminado exitosamente"}
            )
        else:
            return StandardResponse(
                success=False,
                data=None,
                error=ErrorData(
                    error="ROL_NOT_FOUND",
                    detail="Rol no encontrado",
                    code="ROL_NOT_FOUND",
                    message="Rol no encontrado"
                )
            )
    except ServiceError as e:
        return StandardResponse(
            success=False,
            data=None,
            error=ErrorData(
                error=e.code,
                detail=e.message,
                code=e.code,
                message=e.message
            )
        )
