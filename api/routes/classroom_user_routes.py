"""
ClassroomUser Routes

Endpoints para gestión de inscripciones de usuarios en classrooms.
"""

import math
from fastapi import APIRouter, Depends

from api.dependencies import get_classroom_user_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.classroom_user import ClassroomUser
from services.classroom_user.classroom_user_input import CreateClassroomUserInput
from services.classroom_user.classroom_user_service import ClassroomUserService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/classroom-users", tags=["Classroom Users"])


@router.post("/enroll", response_model=StandardResponse[ClassroomUser])
async def enroll_user(
    input: CreateClassroomUserInput,
    service: ClassroomUserService = Depends(get_classroom_user_service)
):
    """
    Inscribir un usuario en un classroom
    
    Args:
        input: Datos de inscripción (user_id y classroom_id)
        service: Servicio de inscripciones (inyectado)
        
    Returns:
        StandardResponse con la inscripción creada
        
    Raises:
        ServiceError: Si usuario no existe, classroom no existe,
                     classroom está cerrado, o usuario ya inscrito
                     
    Example:
        POST /api/classroom-users/enroll
        Body: {"user_id": "...", "classroom_id": "..."}
    """
    try:
        enrollment = await service.enroll_user(input)
        
        return StandardResponse(
            success=True,
            data=enrollment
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


@router.get("", response_model=StandardResponse[PaginatedEntity[ClassroomUser]])
async def get_classroom_users(
    query: QueryFilter,
    service: ClassroomUserService = Depends(get_classroom_user_service)
):
    """
    Listar inscripciones con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de inscripciones (inyectado)
        
    Returns:
        StandardResponse con lista paginada de inscripciones
        
    Examples:
        # Listar usuarios de un classroom
        GET /api/classroom-users?classroom_id=...&limit=50&offset=0
        
        # Listar classrooms de un usuario
        GET /api/classroom-users?student_id=...&limit=50&offset=0
        
        # Listar todas las inscripciones
        GET /api/classroom-users?limit=50&offset=0
    """
    try:
        # Obtener inscripciones y total
        enrollments, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=enrollments,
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
