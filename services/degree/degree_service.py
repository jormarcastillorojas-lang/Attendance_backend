"""
Degree Service - Servicio de gestión de títulos académicos

Maneja la lógica de negocio relacionada con títulos académicos.
"""

import uuid
from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.degree import Degree
from services.degree.degree_input import CreateDegreeInput, UpdateDegreeInput
from services.errors import DEGREE_NAME_ALREADY_EXISTS, DEGREE_NOT_FOUND


class DegreeService:
    def __init__(self, repository: Repository[Degree]):
        self.repository = repository

    async def create(self, input_data: CreateDegreeInput) -> Degree:
        """
        Registra un nuevo título académico validando que no esté duplicado
        
        Args:
            input_data: Datos del título a crear
            
        Returns:
            Título académico creado
            
        Raises:
            ServiceError: Con code DEGREE_NAME_ALREADY_EXISTS si ya existe
        """
        # Validar que no exista otro título con el mismo nombre
        query = QueryFilter()
        query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
        
        existing_degrees = await self.repository.read(query)
        if existing_degrees:
            raise DEGREE_NAME_ALREADY_EXISTS(input_data.name)
        
        # Crear entidad Degree
        degree = Degree(
            id=None,  # Se genera automáticamente en prepare_for_create
            name=input_data.name,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_degree = await self.repository.create(degree)
        return created_degree

    async def update(self, degree_id: uuid.UUID, input_data: UpdateDegreeInput) -> Degree:
        """
        Actualiza un título académico validando que no choque con otro
        
        Args:
            degree_id: ID del título a actualizar
            input_data: Nuevos datos del título
            
        Returns:
            Título académico actualizado
            
        Raises:
            ServiceError: Con code DEGREE_NOT_FOUND o DEGREE_NAME_ALREADY_EXISTS
        """
        # Obtener título existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=degree_id)
        
        degrees = await self.repository.read(query)
        if not degrees:
            raise DEGREE_NOT_FOUND(degree_id)
        
        degree = degrees[0]
        
        # Si se está actualizando el nombre, validar que no esté duplicado
        if input_data.name and input_data.name != degree.name:
            name_query = QueryFilter()
            name_query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
            
            existing_degrees = await self.repository.read(name_query)
            if existing_degrees:
                raise DEGREE_NAME_ALREADY_EXISTS(input_data.name)
            
            # Actualizar nombre
            degree.name = input_data.name
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=degree_id)
        updated_degree = await self.repository.update(update_query, degree)
        
        return updated_degree

    async def read(self, query: QueryFilter) -> Tuple[List[Degree], int]:
        """
        Obtiene títulos académicos con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de degrees, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("name", desc=False)
            degrees, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar alfabéticamente por nombre
        if not query.order_by:
            query.set_order("name", desc=False)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener degrees con el query
        degrees = await self.repository.read(query)
        
        # Obtener total de registros (sin paginación)
        # Crear query sin paginación para contar
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.repository.count(count_query)
        
        return degrees, total

    async def delete(self, degree_id: uuid.UUID) -> bool:
        """
        Elimina un título académico
        
        Args:
            degree_id: ID del título a eliminar
            
        Returns:
            True si se eliminó, False si no existía
            
        Note:
            Si el título tiene entidades asociadas (teacher_profiles),
            la base de datos lanzará un error de integridad referencial.
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=degree_id)
        
        deleted_count = await self.repository.delete(query)
        return deleted_count > 0
