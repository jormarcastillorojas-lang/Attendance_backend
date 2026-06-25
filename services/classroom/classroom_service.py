"""
Classroom Service - Servicio de gestión de aulas/clases

Maneja la lógica de negocio relacionada con classrooms (secciones de cursos).
"""

import time
import uuid
from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.classroom import Classroom
from models.course_class import CourseClass
from models.enums import ClassroomStatus
from models.teacher_profile import TeacherProfile
from services.classroom.classroom_input import CreateClassroomInput
from services.errors import (
    CLASSROOM_ALREADY_CLOSED,
    CLASSROOM_DATE_INVALID,
    CLASSROOM_NOT_FOUND,
    CLASSROOM_TEACHER_NOT_FOUND,
    COURSE_CLASS_NOT_FOUND,
)


class ClassroomService:
    def __init__(
        self,
        classroom_repository: Repository[Classroom],
        teacher_profile_repository: Repository[TeacherProfile],
        course_class_repository: Repository[CourseClass]
    ):
        self.classroom_repository = classroom_repository
        self.teacher_profile_repository = teacher_profile_repository
        self.course_class_repository = course_class_repository

    async def create(self, input_data: CreateClassroomInput) -> Classroom:
        """
        Crea un classroom validando fechas y relaciones FK
        
        Args:
            input_data: Datos del classroom a crear
            
        Returns:
            Classroom creado
            
        Raises:
            ServiceError: Si teacher no existe, course no existe, o fechas inválidas
        """
        # Validar que el teacher_id exista
        if self.teacher_profile_repository:
            teacher_query = QueryFilter()
            teacher_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.teacher_id)
            teachers = await self.teacher_profile_repository.read(teacher_query)
            if not teachers:
                raise CLASSROOM_TEACHER_NOT_FOUND(input_data.teacher_id)
        
        # Validar que el course_class_id exista
        if self.course_class_repository:
            course_query = QueryFilter()
            course_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input_data.course_class_id)
            courses = await self.course_class_repository.read(course_query)
            if not courses:
                raise COURSE_CLASS_NOT_FOUND(input_data.course_class_id)
        
        # Validar que start_date < end_date
        if input_data.start_date >= input_data.end_date:
            raise CLASSROOM_DATE_INVALID(input_data.start_date, input_data.end_date)
        
        # Crear entidad Classroom
        classroom = Classroom(
            id=None,  # Se genera automáticamente en prepare_for_create
            teacher_id=input_data.teacher_id,
            course_class_id=input_data.course_class_id,
            status=ClassroomStatus.ACTIVE,  # Siempre ACTIVE al crear
            finished=None,  # Siempre None al crear
            start_date=input_data.start_date,
            end_date=input_data.end_date,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0,  # Se setea automáticamente en prepare_for_create
            created_by=None,  # Se setea automáticamente en prepare_for_create
            updated_by=None   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_classroom = await self.classroom_repository.create(classroom)
        return created_classroom

    async def read(self, query: QueryFilter) -> Tuple[List[Classroom], int]:
        """
        Obtiene classrooms con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de classrooms, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("start_date", desc=True)
            classrooms, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por fecha de inicio descendente
        if not query.order_by:
            query.set_order("start_date", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener classrooms con el query
        classrooms = await self.classroom_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.classroom_repository.count(count_query)
        
        return classrooms, total

    async def change_teacher(self, classroom_id: uuid.UUID, new_teacher_id: uuid.UUID) -> Classroom:
        """
        Cambia el profesor asignado a un classroom
        
        Args:
            classroom_id: ID del classroom
            new_teacher_id: ID del nuevo profesor
            
        Returns:
            Classroom actualizado
            
        Raises:
            ServiceError: Si classroom no existe o teacher no existe
        """
        # Obtener classroom existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        
        classrooms = await self.classroom_repository.read(query)
        if not classrooms:
            raise CLASSROOM_NOT_FOUND(classroom_id)
        
        classroom = classrooms[0]
        
        # Validar que el nuevo teacher_id exista
        if self.teacher_profile_repository:
            teacher_query = QueryFilter()
            teacher_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=new_teacher_id)
            teachers = await self.teacher_profile_repository.read(teacher_query)
            if not teachers:
                raise CLASSROOM_TEACHER_NOT_FOUND(new_teacher_id)
        
        # Cambiar el teacher_id
        classroom.teacher_id = new_teacher_id
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        updated_classroom = await self.classroom_repository.update(update_query, classroom)
        
        return updated_classroom

    async def finish_classroom(self, classroom_id: uuid.UUID) -> Classroom:
        """
        Finaliza un classroom (cambia status a COMPLETED y setea finished timestamp)
        
        Args:
            classroom_id: ID del classroom a finalizar
            
        Returns:
            Classroom finalizado
            
        Raises:
            ServiceError: Si classroom no existe o ya está cerrado
        """
        # Obtener classroom existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        
        classrooms = await self.classroom_repository.read(query)
        if not classrooms:
            raise CLASSROOM_NOT_FOUND(classroom_id)
        
        classroom = classrooms[0]
        
        # Validar que esté en status ACTIVE
        if classroom.status == ClassroomStatus.COMPLETED:
            raise CLASSROOM_ALREADY_CLOSED(classroom_id)
        
        # Cambiar status y setear finished
        classroom.status = ClassroomStatus.COMPLETED
        classroom.finished = int(time.time())
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        updated_classroom = await self.classroom_repository.update(update_query, classroom)
        
        return updated_classroom
