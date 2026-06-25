"""
Course Class Routes

Endpoints para gestión de cursos/materias.
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_course_class_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.course_class import CourseClass
from services.course_class.course_class_input import CreateCourseClassInput, UpdateCourseClassInput
from services.course_class.course_class_service import CourseClassService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/course-classes", tags=["Course Classes"])


@router.post("", response_model=StandardResponse[CourseClass])
async def create_course_class(
    input: CreateCourseClassInput,
    service: CourseClassService = Depends(get_course_class_service)
):
    """
    Crear un nuevo curso/materia
    
    Args:
        input: Datos del curso a crear
        service: Servicio de cursos (inyectado)
        
    Returns:
        StandardResponse con el curso creado
        
    Raises:
        ServiceError: Si el nombre ya existe (COURSE_CLASS_NAME_ALREADY_EXISTS)
    """
    try:
        course = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=course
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


@router.get("", response_model=StandardResponse[PaginatedEntity[CourseClass]])
async def get_course_classes(
    query: QueryFilter,
    service: CourseClassService = Depends(get_course_class_service)
):
    """
    Listar cursos/materias con filtros y paginación
    
    Args:
        query: Filtros y paginación (query params)
        service: Servicio de cursos (inyectado)
        
    Returns:
        StandardResponse con lista paginada de cursos
        
    Example:
        GET /api/course-classes?limit=50&offset=0
    """
    try:
        # Obtener cursos y total
        courses, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=courses,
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


@router.put("/{id}", response_model=StandardResponse[CourseClass])
async def update_course_class(
    id: UUID,
    input: UpdateCourseClassInput,
    service: CourseClassService = Depends(get_course_class_service)
):
    """
    Actualizar un curso/materia existente
    
    Args:
        id: ID del curso a actualizar
        input: Nuevos datos del curso
        service: Servicio de cursos (inyectado)
        
    Returns:
        StandardResponse con el curso actualizado
        
    Raises:
        ServiceError: Si no existe (COURSE_CLASS_NOT_FOUND) o nombre duplicado (COURSE_CLASS_NAME_ALREADY_EXISTS)
    """
    try:
        course = await service.update(id, input)
        
        return StandardResponse(
            success=True,
            data=course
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
async def delete_course_class(
    id: UUID,
    service: CourseClassService = Depends(get_course_class_service)
):
    """
    Eliminar un curso/materia
    
    Args:
        id: ID del curso a eliminar
        service: Servicio de cursos (inyectado)
        
    Returns:
        StandardResponse con resultado de la eliminación
        
    Note:
        Si el curso tiene classrooms asociados, la BD lanzará error de integridad
    """
    try:
        deleted = await service.delete(id)
        
        if deleted:
            return StandardResponse(
                success=True,
                data={"message": "Curso/Materia eliminado exitosamente"}
            )
        else:
            return StandardResponse(
                success=False,
                data=None,
                error=ErrorData(
                    error="COURSE_CLASS_NOT_FOUND",
                    detail="Curso/Materia no encontrado",
                    code="COURSE_CLASS_NOT_FOUND",
                    message="Curso/Materia no encontrado"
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
