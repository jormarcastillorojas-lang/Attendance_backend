"""
User Routes

Endpoints para gestión de usuarios.
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_user_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.user import User
from services.exceptions import ServiceError
from services.user.user_input import CreateUserInput, UpdateUserInput
from services.user.user_service import UserService

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.post("", response_model=StandardResponse[User])
async def create_user(
    input: CreateUserInput,
    service: UserService = Depends(get_user_service)
):
    """
    Crear un nuevo usuario
    
    Args:
        input: Datos del usuario a crear
        service: Servicio de usuarios (inyectado)
        
    Returns:
        StandardResponse con el usuario creado
        
    Raises:
        ServiceError: Si el rol no existe, email duplicado,documentation_id duplicado o phone duplicado
    """
    try:
        user = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=user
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


@router.get("", response_model=StandardResponse[PaginatedEntity[User]])
async def get_users(
    query: QueryFilter,
    service: UserService = Depends(get_user_service)
):
    """
    Listar usuarios con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de usuarios (inyectado)
        
    Returns:
        StandardResponse con lista paginada de usuarios
        
    Example:
        GET /api/users?limit=50&offset=0
    """
    try:
        # Obtener usuarios y total
        users, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=users,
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


@router.put("/{id}", response_model=StandardResponse[User])
async def update_user(
    id: UUID,
    input: UpdateUserInput,
    service: UserService = Depends(get_user_service)
):
    """
    Actualizar un usuario existente
    
    Args:
        id: ID del usuario a actualizar
        input: Datos a actualizar
        service: Servicio de usuarios (inyectado)
        
    Returns:
        StandardResponse con el usuario actualizado
        
    Raises:
        ServiceError: Si el usuario no existe, rol no existe,
                     email duplicado o phone duplicado
    """
    try:
        user = await service.update(id, input)
        
        return StandardResponse(
            success=True,
            data=user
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
async def delete_user(
    id: UUID,
    service: UserService = Depends(get_user_service)
):
    """
    Eliminar un usuario
    
    Args:
        id: ID del usuario a eliminar
        service: Servicio de usuarios (inyectado)
        
    Returns:
        StandardResponse con resultado de la eliminación
    """
    try:
        deleted = await service.delete(id)
        
        if deleted:
            return StandardResponse(
                success=True,
                data={"message": "Usuario eliminado exitosamente"}
            )
        else:
            return StandardResponse(
                success=False,
                data=None,
                error=ErrorData(
                    error="USER_NOT_FOUND",
                    detail="Usuario no encontrado",
                    code="USER_NOT_FOUND",
                    message="Usuario no encontrado"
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
