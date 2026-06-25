"""
CourseClass Service - Servicio de gestión de cursos/materias

Maneja la lógica de negocio relacionada con cursos y materias.
"""

import uuid
from typing import List, Tuple

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.course_class import CourseClass
from services.course_class.course_class_input import CreateCourseClassInput, UpdateCourseClassInput
from services.errors import COURSE_CLASS_NOT_FOUND, COURSE_CLASS_NAME_ALREADY_EXISTS


class CourseClassService:
    def __init__(self, repository: Repository[CourseClass]):
        self.repository = repository

    async def create(self, input_data: CreateCourseClassInput) -> CourseClass:
        """
        Registra un nuevo curso/materia validando que no esté duplicado
        
        Args:
            input_data: Datos del curso a crear
            
        Returns:
            CourseClass creado
            
        Raises:
            ServiceError: Con code COURSE_CLASS_NAME_ALREADY_EXISTS si ya existe
        """
        # Validar que no exista otro curso con el mismo nombre
        query = QueryFilter()
        query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
        
        existing_courses = await self.repository.read(query)
        if existing_courses:
            raise COURSE_CLASS_NAME_ALREADY_EXISTS(input_data.name)
        
        # Crear entidad CourseClass
        course = CourseClass(
            id=None,  # Se genera automáticamente en prepare_for_create
            name=input_data.name,
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_course = await self.repository.create(course)
        return created_course

    async def read(self, query: QueryFilter) -> Tuple[List[CourseClass], int]:
        """
        Obtiene cursos/materias con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de cursos, total de registros)
            
        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)
            query.set_order("name", desc=False)
            courses, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar alfabéticamente por nombre
        if not query.order_by:
            query.set_order("name", desc=False)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener cursos con el query
        courses = await self.repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.repository.count(count_query)
        
        return courses, total

    async def update(self, course_id: uuid.UUID, input_data: UpdateCourseClassInput) -> CourseClass:
        """
        Actualiza un curso/materia validando que no choque con otro
        
        Args:
            course_id: ID del curso a actualizar
            input_data: Nuevos datos del curso
            
        Returns:
            CourseClass actualizado
            
        Raises:
            ServiceError: Con code COURSE_CLASS_NOT_FOUND o COURSE_CLASS_NAME_ALREADY_EXISTS
        """
        # Obtener curso existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=course_id)
        
        courses = await self.repository.read(query)
        if not courses:
            raise COURSE_CLASS_NOT_FOUND(course_id)
        
        course = courses[0]
        
        # Si se está actualizando el nombre, validar que no esté duplicado
        if input_data.name and input_data.name != course.name:
            name_query = QueryFilter()
            name_query.add_condition("name", Operator.EQ, FieldKind.STRING, value=input_data.name)
            
            existing_courses = await self.repository.read(name_query)
            if existing_courses:
                raise COURSE_CLASS_NAME_ALREADY_EXISTS(input_data.name)
            
            # Actualizar nombre
            course.name = input_data.name
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=course_id)
        updated_course = await self.repository.update(update_query, course)
        
        return updated_course

    async def delete(self, course_id: uuid.UUID) -> bool:
        """
        Elimina un curso/materia
        
        Args:
            course_id: ID del curso a eliminar
            
        Returns:
            True si se eliminó, False si no existía
            
        Note:
            Si el curso tiene classrooms asociados,
            la base de datos lanzará un error de integridad referencial.
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=course_id)
        
        deleted_count = await self.repository.delete(query)
        return deleted_count > 0
