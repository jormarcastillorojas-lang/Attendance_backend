"""
TeacherProfile Service - Servicio de gestión de perfiles de profesores

Maneja la lógica de negocio relacionada con perfiles académicos de profesores.
"""

import uuid
from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.degree import Degree
from models.teacher_profile import TeacherProfile
from models.user import User
from services.teacher_profile.teacher_profile_input import CreateTeacherProfileInput, UpdateTeacherProfileInput
from services.errors import (
    TEACHER_PROFILE_NOT_FOUND,
    TEACHER_PROFILE_ALREADY_EXISTS,
    TEACHER_PROFILE_USER_NOT_FOUND,
    TEACHER_PROFILE_DEGREE_NOT_FOUND
)


class TeacherProfileService:
    def __init__(
        self, 
        teacher_profile_repository: Repository[TeacherProfile],
        user_repository: Repository[User],
        degree_repository: Repository[Degree]
    ):
        self.teacher_profile_repository = teacher_profile_repository
        self.user_repository = user_repository
        self.degree_repository = degree_repository

    async def create(self, input_data: CreateTeacherProfileInput) -> TeacherProfile:
        """
        Crea un perfil docente validando que el usuario y degree existan
        y que el usuario no tenga ya un perfil
        
        Args:
            input_data: Datos del perfil a crear
            
        Returns:
            TeacherProfile creado
            
        Raises:
            ServiceError: Si el usuario no existe, degree no existe,
                         o el usuario ya tiene un perfil
        """
        # Validar que el usuario exista
        user_query = QueryFilter()
        user_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.user_id)
        users = await self.user_repository.read(user_query)
        if not users:
            raise TEACHER_PROFILE_USER_NOT_FOUND(input_data.user_id)
        
        # Validar que el degree exista
        degree_query = QueryFilter()
        degree_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.degree_id)
        degrees = await self.degree_repository.read(degree_query)
        if not degrees:
            raise TEACHER_PROFILE_DEGREE_NOT_FOUND(input_data.degree_id)
        
        # Validar que el usuario no tenga ya un perfil de profesor
        profile_query = QueryFilter()
        profile_query.add_condition("user_id", Operator.EQ, FieldKind.UUID, value=input_data.user_id)
        existing_profiles = await self.teacher_profile_repository.read(profile_query)
        if existing_profiles:
            raise TEACHER_PROFILE_ALREADY_EXISTS(input_data.user_id)
        
        # Crear entidad TeacherProfile
        profile = TeacherProfile(
            id=None,  # Se genera automáticamente en prepare_for_create
            user_id=input_data.user_id,
            degree_id=input_data.degree_id,
            specialization=input_data.specialization or {},
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_profile = await self.teacher_profile_repository.create(profile)
        return created_profile

    async def read(self, query: QueryFilter) -> Tuple[List[TeacherProfile], int]:
        """
        Obtiene perfiles de profesores con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de perfiles, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("created_at", desc=True)
            profiles, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por fecha de creación descendente
        if not query.order_by:
            query.set_order("created_at", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener perfiles con el query
        profiles = await self.teacher_profile_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.teacher_profile_repository.count(count_query)
        
        return profiles, total

    async def update(self, profile_id: uuid.UUID, input_data: UpdateTeacherProfileInput) -> TeacherProfile:
        """
        Actualiza un perfil de profesor
        
        Args:
            profile_id: ID del perfil a actualizar
            input_data: Nuevos datos del perfil
            
        Returns:
            TeacherProfile actualizado
            
        Raises:
            ServiceError: Si el perfil no existe o degree no existe
        """
        # Obtener perfil existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=profile_id)
        
        profiles = await self.teacher_profile_repository.read(query)
        if not profiles:
            raise TEACHER_PROFILE_NOT_FOUND(profile_id)
        
        profile = profiles[0]
        
        # Si se actualiza el degree_id, validar que exista
        if input_data.degree_id and input_data.degree_id != profile.degree_id:
            degree_query = QueryFilter()
            degree_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.degree_id)
            degrees = await self.degree_repository.read(degree_query)
            if not degrees:
                raise TEACHER_PROFILE_DEGREE_NOT_FOUND(input_data.degree_id)
            profile.degree_id = input_data.degree_id
        
        # Actualizar specialization si viene en el input
        if input_data.specialization is not None:
            profile.specialization = input_data.specialization
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=profile_id)
        updated_profile = await self.teacher_profile_repository.update(update_query, profile)
        
        return updated_profile

    async def delete(self, profile_id: uuid.UUID) -> bool:
        """
        Elimina un perfil de profesor
        
        Args:
            profile_id: ID del perfil a eliminar
            
        Returns:
            True si se eliminó, False si no existía
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=profile_id)
        
        deleted_count = await self.teacher_profile_repository.delete(query)
        return deleted_count > 0
