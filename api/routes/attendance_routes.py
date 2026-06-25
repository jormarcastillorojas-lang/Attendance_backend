"""
Attendance Routes

Endpoints para gestión de registros de asistencia.
"""

import math

from fastapi import APIRouter, Depends

from api.dependencies import get_attendance_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.attendance import Attendance
from services.attendance.attendance_service import AttendanceService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/attendances", tags=["Attendances"])


@router.get("", response_model=StandardResponse[PaginatedEntity[Attendance]])
async def get_attendances(
    query: QueryFilter,
    service: AttendanceService = Depends(get_attendance_service)
):
    """
    Listar registros de asistencia con filtros y paginación
    
    Permite filtrar por:
    - attendance_session_id: ID de la sesión de asistencia
    - classroom_user_id: ID del estudiante en el aula
    - status: Estado de asistencia (PRESENT, ABSENTEE, JUSTIFIED)
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de asistencia (inyectado)
        
    Returns:
        StandardResponse con lista paginada de registros de asistencia
        
    Examples:
        # Listar attendances de una sesión
        GET /api/attendances?attendance_session_id=...&limit=50&offset=0
        
        # Listar attendances por status
        GET /api/attendances?status=PRESENT&limit=50&offset=0
        
        # Listar attendances de un estudiante
        GET /api/attendances?classroom_user_id=...&limit=50&offset=0
        
        # Listar todos los attendances
        GET /api/attendances?limit=50&offset=0
    """
    try:
        # Obtener attendances y total
        attendances, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=attendances,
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
