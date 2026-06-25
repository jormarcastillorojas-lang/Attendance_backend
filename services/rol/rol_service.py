"""
Rol Service - Servicio de gestión de roles

Maneja la lógica de negocio relacionada con roles de usuario.
"""

import uuid
from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.rol import Rol
from services.rol.rol_input import CreateRolInput, UpdateRolInput
from services.errors import ROL_NOT_FOUND, ROL_NAME_ALREADY_EXISTS


class RolService:
    def __init__(self, repository: Repository[Rol]):
        self.repository = repository

    async def create(self, input_data: CreateRolInput) -> Rol:
        """
        Registra un nuevo rol validando que no esté duplicado
        
        Args:
            input_data: Datos del rol a crear
            
        Returns:
            Rol creado
            
        Raises:
            ServiceError: Con code ROL_NAME_ALREADY_EXISTS si ya existe
        """
        # Validar que no exista otro rol con el mismo nombre
        query = QueryFilter()
        query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
        
        existing_roles = await self.repository.read(query)
        if existing_roles:
            raise ROL_NAME_ALREADY_EXISTS(input_data.name)
        
        # Crear entidad Rol
        rol = Rol(
            id=None,  # Se genera automáticamente en prepare_for_create
            name=input_data.name,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_rol = await self.repository.create(rol)
        return created_rol

    async def read(self, query: QueryFilter) -> Tuple[List[Rol], int]:
        """
        Obtiene roles con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de roles, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("name", desc=False)
            roles, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar alfabéticamente por nombre
        if not query.order_by:
            query.set_order("name", desc=False)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener roles con el query
        roles = await self.repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.repository.count(count_query)
        
        return roles, total

    async def update(self, rol_id: uuid.UUID, input_data: UpdateRolInput) -> Rol:
        """
        Actualiza un rol validando que no choque con otro
        
        Args:
            rol_id: ID del rol a actualizar
            input_data: Nuevos datos del rol
            
        Returns:
            Rol actualizado
            
        Raises:
            ServiceError: Con code ROL_NOT_FOUND o ROL_NAME_ALREADY_EXISTS
        """
        # Obtener rol existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=rol_id)
        
        roles = await self.repository.read(query)
        if not roles:
            raise ROL_NOT_FOUND(rol_id)
        
        rol = roles[0]
        
        # Si se está actualizando el nombre, validar que no esté duplicado
        if input_data.name and input_data.name != rol.name:
            name_query = QueryFilter()
            name_query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
            
            existing_roles = await self.repository.read(name_query)
            if existing_roles:
                raise ROL_NAME_ALREADY_EXISTS(input_data.name)
            
            # Actualizar nombre
            rol.name = input_data.name
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=rol_id)
        updated_rol = await self.repository.update(update_query, rol)
        
        return updated_rol

    async def delete(self, rol_id: uuid.UUID) -> bool:
        """
        Elimina un rol
        
        Args:
            rol_id: ID del rol a eliminar
            
        Returns:
            True si se eliminó, False si no existía
            
        Note:
            Si el rol tiene usuarios asociados,
            la base de datos lanzará un error de integridad referencial.
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=rol_id)
        
        deleted_count = await self.repository.delete(query)
        return deleted_count > 0
