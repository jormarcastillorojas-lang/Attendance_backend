"""
AttendanceSession Routes

Endpoints para gestión de sesiones de asistencia.
"""

import math

from fastapi import APIRouter, Depends

from api.dependencies import get_attendance_session_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.attendance_session import AttendanceSession
from services.attendance_session.attendance_session_service import AttendanceSessionService
from services.attendance_session.attendance_session_input import (
    CheckInStudentInput,
    CloseSessionInput,
    CreateAttendanceSessionInput,
    JustifyAbsenceInput
)
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/attendance-sessions", tags=["Attendance Sessions"])


@router.post("/start", response_model=StandardResponse[AttendanceSession])
async def start_session(
    input: CreateAttendanceSessionInput,
    service: AttendanceSessionService = Depends(get_attendance_session_service)
):
    """
    Iniciar una sesión de asistencia
    
    Validaciones:
    - Usuario autenticado debe tener perfil de profesor
    - Usuario debe ser el profesor asignado al classroom
    - Classroom debe existir y estar ACTIVE
    - No debe haber otra sesión OPEN en el mismo classroom
    
    Args:
        input: Datos para iniciar sesión (classroom_id)
        service: Servicio de sesiones (inyectado)
        
    Returns:
        StandardResponse con la sesión creada
        
    Raises:
        ServiceError: Si no está autenticado, no es profesor, no es el profesor
                     del classroom, classroom no existe, está cerrado, o ya tiene sesión abierta
        
    Note:
        - session_date y start_time se calculan automáticamente con el timestamp actual
        - El teacher_id se obtiene automáticamente del usuario autenticado
        
    Example:
        POST /api/attendance-sessions/start
        Body: {"classroom_id": "..."}
    """
    try:
        session = await service.start_session(input)
        
        return StandardResponse(
            success=True,
            data=session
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


@router.get("", response_model=StandardResponse[PaginatedEntity[AttendanceSession]])
async def get_attendance_sessions(
    query: QueryFilter,
    service: AttendanceSessionService = Depends(get_attendance_session_service)
):
    """
    Listar sesiones de asistencia con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de sesiones (inyectado)
        
    Returns:
        StandardResponse con lista paginada de sesiones
        
    Examples:
        # Listar sesiones de un classroom
        GET /api/attendance-sessions?classroom_id=...&limit=50&offset=0
        
        # Listar sesiones abiertas
        GET /api/attendance-sessions?status=open&limit=50&offset=0
        
        # Listar todas las sesiones
        GET /api/attendance-sessions?limit=50&offset=0
    """
    try:
        # Obtener sesiones y total
        sessions, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=sessions,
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


@router.put("/close", response_model=StandardResponse[AttendanceSession])
async def close_session(
    input: CloseSessionInput,
    service: AttendanceSessionService = Depends(get_attendance_session_service)
):
    """
    Cerrar una sesión de asistencia
    
    Validaciones:
    - Usuario autenticado debe tener perfil de profesor
    - Usuario debe ser el profesor asignado al classroom de la sesión
    - Sesión debe existir y estar OPEN
    
    Args:
        input: Datos para cerrar sesión (session_id)
        service: Servicio de sesiones (inyectado)
        
    Returns:
        StandardResponse con la sesión cerrada
        
    Raises:
        ServiceError: Si no está autenticado, no es profesor, no es el profesor
                     del classroom, sesión no existe o ya está cerrada
        
    Note:
        - end_time se calcula automáticamente con el timestamp actual
        - El teacher_id se obtiene automáticamente del usuario autenticado
        
    Example:
        PUT /api/attendance-sessions/close
        Body: {"session_id": "..."}
    """
    try:
        session = await service.close_session(input)
        
        return StandardResponse(
            success=True,
            data=session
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


@router.put("/check-in", response_model=StandardResponse)
async def check_in_student(
    input: CheckInStudentInput,
    service: AttendanceSessionService = Depends(get_attendance_session_service)
):
    """
    Registrar check-in de un estudiante en una sesión activa (solo profesor)
    
    Validaciones:
    - Usuario autenticado es profesor del classroom
    - Sesión existe y está OPEN
    - Registro de attendance existe
    - No tiene check-in previo
    
    Args:
        input: Datos del check-in (session_id, classroom_user_id)
        service: Servicio de sesiones (inyectado)
        
    Returns:
        StandardResponse con el registro de asistencia actualizado
        
    Raises:
        ServiceError: Si no autorizado, sesión no existe/cerrada, 
                     attendance no encontrado, o ya tiene check-in
        
    Example:
        PUT /api/attendance-sessions/check-in
        Body: {"session_id": "...", "classroom_user_id": "..."}
    """
    try:
        attendance = await service.check_in_student(input)
        
        return StandardResponse(
            success=True,
            data=attendance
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


@router.put("/justify-absence", response_model=StandardResponse)
async def justify_absence(
    input: JustifyAbsenceInput,
    service: AttendanceSessionService = Depends(get_attendance_session_service)
):
    """
    Justificar ausencia de un estudiante (solo profesor)
    
    Validaciones:
    - Usuario autenticado es profesor del classroom
    - Sesión existe
    - Registro de attendance existe
    - Status actual es ABSENTEE
    
    Args:
        input: Datos de justificación (session_id, classroom_user_id)
        service: Servicio de sesiones (inyectado)
        
    Returns:
        StandardResponse con el registro de asistencia actualizado
        
    Raises:
        ServiceError: Si no autorizado, sesión no existe, 
                     attendance no encontrado, o ya está justificado
        
    Example:
        PUT /api/attendance-sessions/justify-absence
        Body: {"session_id": "...", "classroom_user_id": "..."}
    """
    try:
        attendance = await service.justify_absence(input)
        
        return StandardResponse(
            success=True,
            data=attendance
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
