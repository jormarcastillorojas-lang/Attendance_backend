"""
Teacher Profile Routes

Endpoints para gestión de perfiles de profesores.
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_teacher_profile_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.teacher_profile import TeacherProfile
from services.teacher_profile.teacher_profile_input import CreateTeacherProfileInput, UpdateTeacherProfileInput
from services.teacher_profile.teacher_profile_service import TeacherProfileService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/teacher-profiles", tags=["Teacher Profiles"])


@router.post("", response_model=StandardResponse[TeacherProfile])
async def create_teacher_profile(
    input: CreateTeacherProfileInput,
    service: TeacherProfileService = Depends(get_teacher_profile_service)
):
    """
    Crear un nuevo perfil de profesor
    
    Args:
        input: Datos del perfil a crear
        service: Servicio de perfiles de profesor (inyectado)
        
    Returns:
        StandardResponse con el perfil creado
        
    Raises:
        ServiceError: Si el usuario no existe, degree no existe,
                     o el usuario ya tiene un perfil
    """
    try:
        profile = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=profile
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


@router.get("", response_model=StandardResponse[PaginatedEntity[TeacherProfile]])
async def get_teacher_profiles(
    query: QueryFilter,
    service: TeacherProfileService = Depends(get_teacher_profile_service)
):
    """
    Listar perfiles de profesores con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de perfiles de profesor (inyectado)
        
    Returns:
        StandardResponse con lista paginada de perfiles
        
    Example:
        GET /api/teacher-profiles?limit=50&offset=0
    """
    try:
        # Obtener perfiles y total
        profiles, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=profiles,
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


@router.put("/{id}", response_model=StandardResponse[TeacherProfile])
async def update_teacher_profile(
    id: UUID,
    input: UpdateTeacherProfileInput,
    service: TeacherProfileService = Depends(get_teacher_profile_service)
):
    """
    Actualizar un perfil de profesor existente
    
    Args:
        id: ID del perfil a actualizar
        input: Nuevos datos del perfil
        service: Servicio de perfiles de profesor (inyectado)
        
    Returns:
        StandardResponse con el perfil actualizado
        
    Raises:
        ServiceError: Si el perfil no existe o degree no existe
    """
    try:
        profile = await service.update(id, input)
        
        return StandardResponse(
            success=True,
            data=profile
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
async def delete_teacher_profile(
    id: UUID,
    service: TeacherProfileService = Depends(get_teacher_profile_service)
):
    """
    Eliminar un perfil de profesor
    
    Args:
        id: ID del perfil a eliminar
        service: Servicio de perfiles de profesor (inyectado)
        
    Returns:
        StandardResponse con resultado de la eliminación
    """
    try:
        deleted = await service.delete(id)
        
        if deleted:
            return StandardResponse(
                success=True,
                data={"message": "Perfil de profesor eliminado exitosamente"}
            )
        else:
            return StandardResponse(
                success=False,
                data=None,
                error=ErrorData(
                    error="TEACHER_PROFILE_NOT_FOUND",
                    detail="Perfil de profesor no encontrado",
                    code="TEACHER_PROFILE_NOT_FOUND",
                    message="Perfil de profesor no encontrado"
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
