"""
Repository - Interface genérica para repositorios

Define el contrato que deben cumplir todas las implementaciones de repositorio.
"""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional
from domain.query.query_filter import QueryFilter
from domain.entities.entity import Entity

T = TypeVar('T', bound=Entity)


class Repository(ABC, Generic[T]):
    """
    Clase abstracta genérica para repositorios

    Define el contrato que deben cumplir todas las implementaciones
    de repositorio (PostgreSQL, MongoDB, etc.)

    Type parameter:
        T: Tipo de entidad que maneja el repositorio (debe heredar de Entity)
    """

    @abstractmethod
    async def create(self, entity: T) -> T:
        """
        Crea una nueva entidad en el repositorio

        Args:
            entity: Entidad a crear

        Returns:
            Entidad creada (puede incluir campos generados como ID)

        Raises:
            DuplicateEntityError: Si ya existe una entidad con valores únicos duplicados
            ValidationError: Si la entidad no cumple con las reglas de validación
        """

    @abstractmethod
    async def read(self, query: QueryFilter) -> List[T]:
        """
        Lee entidades que cumplan con el filtro especificado

        SIEMPRE retorna una lista, incluso si se busca una sola entidad.
        La lista estará vacía si no hay coincidencias.

        Args:
            query: Filtro de búsqueda (incluye paginación y ordenamiento)

        Returns:
            Lista de entidades (puede ser vacía si no hay coincidencias)
        """

    @abstractmethod
    async def update(self, query: QueryFilter, entity: T) -> T:
        """
        Actualiza UNA entidad que cumpla con el filtro especificado

        Args:
            query: Filtro para encontrar la entidad a actualizar
            entity: Entidad con los nuevos valores

        Returns:
            Entidad actualizada

        Raises:
            EntityNotFoundError: Si no se encuentra la entidad
            ValidationError: Si los nuevos valores no son válidos
        """

    @abstractmethod
    async def delete(self, query: QueryFilter) -> int:
        """
        Elimina entidades que cumplan con el filtro especificado

        Args:
            query: Filtro para encontrar entidades a eliminar

        Returns:
            Número de entidades eliminadas
        """

    @abstractmethod
    async def count(self, query: Optional[QueryFilter] = None) -> int:
        """
        Cuenta entidades que cumplan con el filtro especificado

        Args:
            query: Filtro opcional (si es None, cuenta todas las entidades)

        Returns:
            Número de entidades que cumplen el filtro
        """
