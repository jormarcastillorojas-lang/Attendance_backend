"""
User Service - Servicio de gestión de usuarios

Maneja la lógica de negocio relacionada con usuarios.
"""

import time
import uuid
from typing import List, Optional, Tuple
from uuid import UUID

import bcrypt

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.rol import Rol
from models.user import User
from services.user.user_input import CreateUserInput, UpdateUserInput
from services.errors import (
    USER_NOT_FOUND,
    USER_EMAIL_ALREADY_EXISTS,
    USER_DOCUMENTATION_ID_ALREADY_EXISTS,
    USER_PHONE_ALREADY_EXISTS,
    ROL_NOT_FOUND
)


class UserService:
    def __init__(self, user_repository: Repository[User], rol_repository: Repository[Rol]):
        self.user_repository = user_repository
        self.rol_repository = rol_repository

    async def create(self, input_data: CreateUserInput) -> User:
        """
        Registra un usuario validando que no existan duplicados
        y protegiendo la contraseña
        
        Args:
            input_data: Datos del usuario a crear
            
        Returns:
            Usuario creado
            
        Raises:
            ServiceError: Si el rol no existe, email duplicado, 
                         documentation_id duplicado o phone duplicado
        """
        # Validar que el rol exista
        rol_query = QueryFilter()
        rol_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.rol_id)
        roles = await self.rol_repository.read(rol_query)
        if not roles:
            raise ROL_NOT_FOUND(input_data.rol_id)
        
        # Validar que el email no esté duplicado
        email_query = QueryFilter()
        email_query.add_condition("email", Operator.EQ, FieldKind.STRING, value=input_data.email)
        existing_users = await self.user_repository.read(email_query)
        if existing_users:
            raise USER_EMAIL_ALREADY_EXISTS(input_data.email)
        
        # Validar que el documentation_id no esté duplicado
        doc_query = QueryFilter()
        doc_query.add_condition("documentation_id", Operator.EQ, FieldKind.STRING, value=input_data.documentation_id)
        existing_users = await self.user_repository.read(doc_query)
        if existing_users:
            raise USER_DOCUMENTATION_ID_ALREADY_EXISTS(input_data.documentation_id)
        
        # Validar que el phone no esté duplicado
        phone_query = QueryFilter()
        phone_query.add_condition("phone", Operator.EQ, FieldKind.STRING, value=input_data.phone)
        existing_users = await self.user_repository.read(phone_query)
        if existing_users:
            raise USER_PHONE_ALREADY_EXISTS(input_data.phone)
        
        # Hashear contraseña con bcrypt
        hashed_password = bcrypt.hashpw(
            input_data.password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        # Crear entidad User
        user = User(
            id=None,  # Se genera automáticamente en prepare_for_create
            first_name=input_data.first_name,
            last_name=input_data.last_name,
            documentation_id=input_data.documentation_id,
            phone=input_data.phone,
            email=input_data.email,
            password=hashed_password,
            rol_id=input_data.rol_id,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0,  # Se setea automáticamente en prepare_for_create
            created_by=None,  # Se setea automáticamente en prepare_for_create
            updated_by=None   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_user = await self.user_repository.create(user)
        return created_user

    async def read(self, query: QueryFilter) -> Tuple[List[User], int]:
        """
        Obtiene usuarios con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de usuarios, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("created_at", desc=True)
            users, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por fecha de creación descendente
        if not query.order_by:
            query.set_order("created_at", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener usuarios con el query
        users = await self.user_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.user_repository.count(count_query)
        
        return users, total

    async def update(self, user_id: uuid.UUID, input_data: UpdateUserInput) -> User:
        """
        Actualiza un usuario validando duplicados
        
        Args:
            user_id: ID del usuario a actualizar
            input_data: Nuevos datos del usuario
            
        Returns:
            Usuario actualizado
            
        Raises:
            ServiceError: Si el usuario no existe, rol no existe,
                         email duplicado o phone duplicado
        """
        # Obtener usuario existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        users = await self.user_repository.read(query)
        if not users:
            raise USER_NOT_FOUND(user_id)
        
        user = users[0]
        
        # Si se actualiza el email, validar que no esté duplicado
        if input_data.email and input_data.email != user.email:
            email_query = QueryFilter()
            email_query.add_condition("email", Operator.EQ, FieldKind.STRING, value=input_data.email)
            existing_users = await self.user_repository.read(email_query)
            if existing_users:
                raise USER_EMAIL_ALREADY_EXISTS(input_data.email)
            user.email = input_data.email
        
        # Si se actualiza el phone, validar que no esté duplicado
        if input_data.phone and input_data.phone != user.phone:
            phone_query = QueryFilter()
            phone_query.add_condition("phone", Operator.EQ, FieldKind.STRING, value=input_data.phone)
            existing_users = await self.user_repository.read(phone_query)
            if existing_users:
                raise USER_PHONE_ALREADY_EXISTS(input_data.phone)
            user.phone = input_data.phone
        
        # Si se actualiza el rol, validar que exista
        if input_data.rol_id and input_data.rol_id != user.rol_id:
            rol_query = QueryFilter()
            rol_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.rol_id)
            roles = await self.rol_repository.read(rol_query)
            if not roles:
                raise ROL_NOT_FOUND(input_data.rol_id)
            user.rol_id = input_data.rol_id
        
        # Si se actualiza la contraseña, hashear
        if input_data.password:
            hashed_password = bcrypt.hashpw(
                input_data.password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')
            user.password = hashed_password
        
        # Actualizar otros campos opcionales
        if input_data.first_name:
            user.first_name = input_data.first_name
        if input_data.last_name:
            user.last_name = input_data.last_name
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        updated_user = await self.user_repository.update(update_query, user)
        
        return updated_user

    async def delete(self, user_id: uuid.UUID) -> bool:
        """
        Elimina un usuario
        
        Args:
            user_id: ID del usuario a eliminar
            
        Returns:
            True si se eliminó, False si no existía
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        deleted_count = await self.user_repository.delete(query)
        return deleted_count > 0

    async def create_default_admin(
        self,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        documentation_id: str,
        phone: str,
        rol_id: UUID
    ) -> Optional[User]:
        """
        Crea usuario administrador por defecto si no existe
        
        Args:
            email: Email del administrador
            password: Contraseña en texto plano (será hasheada)
            first_name: Nombre del administrador
            last_name: Apellido del administrador
            documentation_id: Documento de identidad
            phone: Teléfono
            rol_id: UUID del rol administrador
            
        Returns:
            User creado o None si ya existía
        """
        # Verificar si ya existe un usuario con ese email
        query = QueryFilter()
        query.add_condition("email", Operator.EQ, FieldKind.STRING, value=email)
        
        existing_users = await self.user_repository.read(query)
        if existing_users:
            return None  # Ya existe
        
        # Crear usuario admin
        admin_id = uuid.uuid4()
        current_time = int(time.time())
        
        # Hashear contraseña con bcrypt
        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')
        
        admin_user = User(
            id=admin_id,
            first_name=first_name,
            last_name=last_name,
            documentation_id=documentation_id,
            phone=phone,
            email=email,
            password=hashed_password,
            rol_id=rol_id,
            created_at=current_time,
            updated_at=current_time,
            created_by=admin_id,  # Se auto-crea
            updated_by=admin_id   # Se auto-crea
        )
        
        created_user = await self.user_repository.create(admin_user)
        return created_user
