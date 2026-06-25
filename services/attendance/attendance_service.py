"""
Attendance Service - Servicio de gestión de registros de asistencia

Maneja la lógica de negocio relacionada con registros individuales de asistencia.
"""

from typing import List, Tuple

from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.attendance import Attendance


class AttendanceService:
    """
    Servicio para gestión de registros de asistencia
    
    Proporciona operaciones de lectura para registros de asistencia individuales.
    """
    
    def __init__(self, attendance_repository: Repository[Attendance]):
        """
        Inicializa el servicio de asistencia
        
        Args:
            attendance_repository: Repositorio de registros de asistencia
        """
        self.attendance_repository = attendance_repository

    async def read(self, query: QueryFilter) -> Tuple[List[Attendance], int]:
        """
        Obtener registros de asistencia con filtros y paginación
        
        Permite filtrar por:
        - attendance_session_id: ID de la sesión
        - classroom_user_id: ID del estudiante en el aula
        - status: Estado de asistencia (PRESENT, ABSENTEE, JUSTIFIED)
        - Y cualquier otro campo de la tabla attendance
        
        Args:
            query: Filtros, ordenamiento y paginación
            
        Returns:
            Tupla con (lista de attendances, total de registros)
            
        Example:
            # Obtener attendances de una sesión
            query = QueryFilter()
            query.add_condition("attendance_session_id", Operator.EQ, FieldKind.UUID, value=session_id)
            query.set_pagination(limit=50, offset=0)
            attendances, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por check_in descendente
        if not query.order_by:
            query.set_order("check_in", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener attendances con el query
        attendances = await self.attendance_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.attendance_repository.count(count_query)
        
        return attendances, total
