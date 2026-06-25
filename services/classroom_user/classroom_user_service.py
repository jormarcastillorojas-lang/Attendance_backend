"""
ClassroomUser Service - Servicio de gestión de inscripciones de usuarios en classrooms

Maneja la lógica de negocio relacionada con la inscripción de usuarios en classrooms.
"""

from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.classroom import Classroom
from models.classroom_user import ClassroomUser
from models.enums import ClassroomStatus
from models.user import User
from services.classroom_user.classroom_user_input import CreateClassroomUserInput
from services.errors import (
    USER_NOT_FOUND,
    CLASSROOM_NOT_FOUND,
    CLASSROOM_ALREADY_CLOSED,
    USER_ALREADY_ENROLLED
)


class ClassroomUserService:
    def __init__(
        self,
        classroom_user_repository: Repository[ClassroomUser],
        user_repository: Repository[User],
        classroom_repository: Repository[Classroom]
    ):
        self.classroom_user_repository = classroom_user_repository
        self.user_repository = user_repository
        self.classroom_repository = classroom_repository

    async def enroll_user(self, input_data: CreateClassroomUserInput) -> ClassroomUser:
        """
        Inscribe a un usuario en un classroom
        
        Args:
            input_data: Datos de inscripción (user_id y classroom_id)
            
        Returns:
            ClassroomUser creado
            
        Raises:
            ServiceError: Si usuario no existe, classroom no existe,
                         classroom está cerrado, o usuario ya inscrito
        """
        # Validar que el usuario exista
        user_query = QueryFilter()
        user_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.user_id)
        users = await self.user_repository.read(user_query)
        if not users:
            raise USER_NOT_FOUND(input_data.user_id)
        
        # Validar que el classroom exista
        classroom_query = QueryFilter()
        classroom_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.classroom_id)
        classrooms = await self.classroom_repository.read(classroom_query)
        if not classrooms:
            raise CLASSROOM_NOT_FOUND(input_data.classroom_id)
        
        # Validar que el classroom esté ACTIVE
        classroom = classrooms[0]
        if classroom.status == ClassroomStatus.COMPLETED:
            raise CLASSROOM_ALREADY_CLOSED(input_data.classroom_id)
        
        # Validar que el usuario no esté ya inscrito
        enrollment_query = QueryFilter()
        enrollment_query.add_condition("student_id", Operator.EQ, FieldKind.UUID, value=input_data.user_id)
        enrollment_query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=input_data.classroom_id)
        enrollment_query.set_logical_operator("AND")
        
        existing_enrollments = await self.classroom_user_repository.read(enrollment_query)
        if existing_enrollments:
            raise USER_ALREADY_ENROLLED(input_data.user_id, input_data.classroom_id)
        
        # Crear entidad ClassroomUser
        # Nota: El campo del modelo se llama student_id, pero recibimos user_id
        classroom_user = ClassroomUser(
            id=None,  # Se genera automáticamente en prepare_for_create
            student_id=input_data.user_id,  # Mapear user_id al campo student_id del modelo
            classroom_id=input_data.classroom_id,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0,  # Se setea automáticamente en prepare_for_create
            created_by=None,  # Se setea automáticamente en prepare_for_create
            updated_by=None   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_enrollment = await self.classroom_user_repository.create(classroom_user)
        return created_enrollment

    async def read(self, query: QueryFilter) -> Tuple[List[ClassroomUser], int]:
        """
        Obtiene inscripciones con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de inscripciones, total de registros)
            
        Example:
            # Listar usuarios de un classroom
            query = QueryFilter()
            query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
            query.set_pagination(limit=50, offset=0)
            enrollments, total = await service.read(query)
            
            # Listar classrooms de un usuario
            query = QueryFilter()
            query.add_condition("student_id", Operator.EQ, FieldKind.UUID, value=user_id)
            enrollments, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por fecha de creación descendente
        if not query.order_by:
            query.set_order("created_at", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener inscripciones con el query
        enrollments = await self.classroom_user_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.classroom_user_repository.count(count_query)
        
        return enrollments, total
