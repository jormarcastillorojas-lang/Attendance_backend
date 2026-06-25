"""
Degree Routes

Endpoints para gestión de carreras/grados académicos.
"""

import math
from uuid import UUID

from fastapi import APIRouter, Depends

from api.dependencies import get_degree_service
from api.responses import ErrorData, PaginatedEntity, StandardResponse
from domain.query.query_filter import QueryFilter
from models.degree import Degree
from services.degree.degree_input import (
    CreateDegreeInput,
    UpdateDegreeInput,
)
from services.degree.degree_service import DegreeService
from services.exceptions import ServiceError

router = APIRouter(prefix="/api/degrees", tags=["Degrees"])


@router.post("", response_model=StandardResponse[Degree])
async def create_degree(
    input: CreateDegreeInput,
    service: DegreeService = Depends(get_degree_service)
):
    """
    Crear una nueva carrera/grado académico
    
    Args:
        input: Datos del título académico a crear
        service: Servicio de degrees (inyectado)
        
    Returns:
        StandardResponse con el título académico creado
        
    Raises:
        ServiceError: Si el nombre ya existe (DEGREE_NAME_ALREADY_EXISTS)
    """
    try:
        degree = await service.create(input)
        
        return StandardResponse(
            success=True,
            data=degree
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


@router.get("", response_model=StandardResponse[PaginatedEntity[Degree]])
async def get_degrees(
    query: QueryFilter,
    service: DegreeService = Depends(get_degree_service)
):
    """
    Listar carreras/grados académicos con filtros y paginación
    
    Args:
        query: Filtro de búsqueda con paginación y ordenamiento
        service: Servicio de degrees (inyectado)
        
    Returns:
        StandardResponse con PaginatedEntity de títulos académicos
        
    Example:
        GET /api/degrees?limit=50&offset=0
    """
    try:
        # Obtener degrees y total
        degrees, total = await service.read(query)
        
        # Calcular paginación
        limit = query.limit or 50
        offset = query.offset or 0
        page = (offset // limit) + 1
        total_pages = math.ceil(total / limit) if limit > 0 else 0
        
        # Construir respuesta paginada
        paginated = PaginatedEntity(
            elements=degrees,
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


@router.put("/{id}", response_model=StandardResponse[Degree])
async def update_degree(
    id: UUID,
    input: UpdateDegreeInput,
    service: DegreeService = Depends(get_degree_service)
):
    """
    Actualizar una carrera/grado académico existente
    
    Args:
        id: UUID del título académico a actualizar
        input: Nuevos datos del título académico
        service: Servicio de degrees (inyectado)
        
    Returns:
        StandardResponse con el título académico actualizado
        
    Raises:
        ServiceError: Si no existe (DEGREE_NOT_FOUND) o nombre duplicado (DEGREE_NAME_ALREADY_EXISTS)
    """
    try:
        degree = await service.update(id, input)
        
        return StandardResponse(
            success=True,
            data=degree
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
async def delete_degree(
    id: UUID,
    service: DegreeService = Depends(get_degree_service)
):
    """
    Eliminar una carrera/grado académico
    
    Args:
        id: UUID del título académico a eliminar
        service: Servicio de degrees (inyectado)
        
    Returns:
        StandardResponse con mensaje de confirmación
        
    Note:
        Si el título tiene teacher_profiles asociados, la BD lanzará error de integridad
    """
    try:
        deleted = await service.delete(id)
        
        if deleted:
            return StandardResponse(
                success=True,
                data={"message": "Título académico eliminado exitosamente"}
            )
        else:
            return StandardResponse(
                success=False,
                data=None,
                error=ErrorData(
                    error="DEGREE_NOT_FOUND",
                    detail="Título académico no encontrado",
                    code="DEGREE_NOT_FOUND",
                    message="Título académico no encontrado"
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
