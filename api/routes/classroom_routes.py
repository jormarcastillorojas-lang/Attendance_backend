"""
Classroom Routes

Endpoints para gestión de aulas/clases (secciones de cursos).
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_classroom_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.classroom import Classroom
from services.classroom.classroom_input import CreateClassroomInput
from services.classroom.classroom_service import ClassroomService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/classrooms", tags=["Classrooms"])


@router.post("", response_model=StandardResponse[Classroom])
async def create_classroom(
    input: CreateClassroomInput,
    service: ClassroomService = Depends(get_classroom_service)
):
    """
    Crear un nuevo classroom
    
    Args:
        input: Datos del classroom a crear
        service: Servicio de classrooms (inyectado)
        
    Returns:
        StandardResponse con el classroom creado
        
    Raises:
        ServiceError: Si teacher no existe, course no existe, o fechas inválidas
    """
    try:
        classroom = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=classroom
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


@router.get("", response_model=StandardResponse[PaginatedEntity[Classroom]])
async def get_classrooms(
    query: QueryFilter,
    service: ClassroomService = Depends(get_classroom_service)
):
    """
    Listar classrooms con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de classrooms (inyectado)
        
    Returns:
        StandardResponse con lista paginada de classrooms
        
    Example:
        GET /api/classrooms?limit=50&offset=0
    """
    try:
        # Obtener classrooms y total
        classrooms, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=classrooms,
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


@router.put("/{id}/change-teacher", response_model=StandardResponse[Classroom])
async def change_classroom_teacher(
    id: UUID,
    new_teacher_id: UUID,
    service: ClassroomService = Depends(get_classroom_service)
):
    """
    Cambiar el profesor asignado a un classroom
    
    Args:
        id: ID del classroom
        new_teacher_id: ID del nuevo profesor (query param)
        service: Servicio de classrooms (inyectado)
        
    Returns:
        StandardResponse con el classroom actualizado
        
    Raises:
        ServiceError: Si classroom no existe o teacher no existe
        
    Example:
        PUT /api/classrooms/{id}/change-teacher?new_teacher_id=...
    """
    try:
        classroom = await service.change_teacher(id, new_teacher_id)
        
        return StandardResponse(
            success=True,
            data=classroom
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


@router.put("/{id}/finish", response_model=StandardResponse[Classroom])
async def finish_classroom(
    id: UUID,
    service: ClassroomService = Depends(get_classroom_service)
):
    """
    Finalizar un classroom (cambiar status a COMPLETED)
    
    Args:
        id: ID del classroom a finalizar
        service: Servicio de classrooms (inyectado)
        
    Returns:
        StandardResponse con el classroom finalizado
        
    Raises:
        ServiceError: Si classroom no existe o ya está cerrado
        
    Example:
        PUT /api/classrooms/{id}/finish
    """
    try:
        classroom = await service.finish_classroom(id)
        
        return StandardResponse(
            success=True,
            data=classroom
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
