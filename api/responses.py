"""
API Response Models

Modelos estándar de respuesta para todos los endpoints de la API.
"""

from typing import Optional, TypeVar, Generic, List
from pydantic import BaseModel

T = TypeVar('T')


class ErrorData(BaseModel):
    """
    Datos del error cuando success=False
    
    Attributes:
        error: Tipo de error (ej: "EntityNotFound")
        detail: Descripción detallada del error
        code: Código de error (ej: "ROL_NOT_FOUND")
        message: Mensaje legible para el usuario
    """
    error: str
    detail: str
    code: str
    message: str


class PaginatedEntity(BaseModel, Generic[T]):
    """
    Respuesta paginada para listados
    
    Attributes:
        elements: Lista de elementos encontrados
        page: Página actual
        page_size: Tamaño de página
        total: Total de registros disponibles
        total_pages: Total de páginas
    """
    elements: List[T]
    page: int
    page_size: int
    total: int
    total_pages: int


class StandardResponse(BaseModel, Generic[T]):
    """
    Respuesta estándar para todos los endpoints
    
    Attributes:
        success: Indica si la operación fue exitosa
        data: Datos de la respuesta (cuando success=True)
        error: Datos del error (cuando success=False)
    """
    success: bool
    data: Optional[T] = None
    error: Optional[ErrorData] = None
