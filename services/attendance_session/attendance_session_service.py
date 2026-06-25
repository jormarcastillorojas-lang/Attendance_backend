"""
AttendanceSession Service - Servicio de gestión de sesiones de asistencia

Maneja la lógica de negocio relacionada con sesiones de asistencia en classrooms.
"""

import time
from typing import List, Tuple

from domain.context import get_current_user_id
from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.attendance import Attendance
from models.attendance_session import AttendanceSession
from models.classroom import Classroom
from models.classroom_user import ClassroomUser
from models.enums import AttendanceStatus, ClassroomStatus, SessionStatus
from models.teacher_profile import TeacherProfile
from services.attendance_session.attendance_session_input import (
    CheckInStudentInput,
    CloseSessionInput,
    CreateAttendanceSessionInput,
    JustifyAbsenceInput,
)
from services.errors import (
    ATTENDANCE_ALREADY_JUSTIFIED,
    ATTENDANCE_NOT_FOUND,
    CLASSROOM_ALREADY_CLOSED,
    CLASSROOM_NOT_FOUND,
    SESSION_ALREADY_FINISHED,
    SESSION_ALREADY_OPEN,
    SESSION_NOT_FOUND,
    STUDENT_ALREADY_CHECKED_IN,
    TEACHER_NOT_AUTHORIZED,
    UNAUTHORIZED,
    USER_NOT_TEACHER,
)


class AttendanceSessionService:
    def __init__(
        self,
        attendance_session_repository: Repository[AttendanceSession],
        classroom_repository: Repository[Classroom],
        teacher_profile_repository: Repository[TeacherProfile],
        classroom_user_repository: Repository[ClassroomUser],
        attendance_repository: Repository[Attendance]
    ):
        self.attendance_session_repository = attendance_session_repository
        self.classroom_repository = classroom_repository
        self.teacher_profile_repository = teacher_profile_repository
        self.classroom_user_repository = classroom_user_repository
        self.attendance_repository = attendance_repository

    async def start_session(self, input_data: CreateAttendanceSessionInput) -> AttendanceSession:
        """
        Inicia una sesión de asistencia calculando automáticamente fecha y hora
        
        Validaciones:
        - Usuario autenticado debe tener perfil de profesor
        - Usuario debe ser el profesor asignado al classroom
        - Classroom debe existir y estar ACTIVE
        - No debe haber otra sesión OPEN en el mismo classroom
        
        Crea automáticamente registros de asistencia para todos los estudiantes inscritos
        con status ABSENTEE y check_in en 0.
        
        Args:
            input_data: Datos para iniciar sesión (classroom_id)
            
        Returns:
            AttendanceSession creado
            
        Raises:
            ServiceError: Si no está autenticado, no es profesor, no es el profesor
                         del classroom, classroom no existe, está cerrado, o ya tiene sesión abierta
        """
        classroom_id = input_data.classroom_id
        
        # Obtener user_id del contexto (usuario autenticado)
        user_id = get_current_user_id()
        if not user_id:
            raise UNAUTHORIZED()
        
        # Buscar TeacherProfile del usuario autenticado
        teacher_query = QueryFilter()
        teacher_query.add_condition("user_id", Operator.EQ, FieldKind.UUID, value=user_id)
        teacher_profiles = await self.teacher_profile_repository.read(teacher_query)
        if not teacher_profiles:
            raise USER_NOT_TEACHER(user_id)
        teacher_profile_id = teacher_profiles[0].id
        
        # Validar que el classroom exista
        classroom_query = QueryFilter()
        classroom_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        classrooms = await self.classroom_repository.read(classroom_query)
        if not classrooms:
            raise CLASSROOM_NOT_FOUND(classroom_id)
        
        classroom = classrooms[0]
        
        # Validar que el classroom esté ACTIVE
        if classroom.status == ClassroomStatus.COMPLETED:
            raise CLASSROOM_ALREADY_CLOSED(classroom_id)
        
        # Validar que el usuario sea el profesor del classroom
        if classroom.teacher_id != teacher_profile_id:
            raise TEACHER_NOT_AUTHORIZED(user_id, classroom_id)
        
        # Validar que no haya otra sesión OPEN en el mismo classroom
        open_session_query = QueryFilter()
        open_session_query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        open_session_query.add_condition("status", Operator.EQ, FieldKind.STRING, value=SessionStatus.OPEN.value)
        open_session_query.set_logical_operator("AND")
        
        existing_open_sessions = await self.attendance_session_repository.read(open_session_query)
        if existing_open_sessions:
            raise SESSION_ALREADY_OPEN(classroom_id)
        
        # Calcular timestamp actual
        current_timestamp = int(time.time())
        
        # Crear entidad AttendanceSession
        session = AttendanceSession(
            id=None,  # Se genera automáticamente en prepare_for_create
            classroom_id=classroom_id,
            session_date=current_timestamp,  # Fecha/hora actual
            start_time=current_timestamp,  # Hora de inicio actual
            end_time=0,  # Se setea al cerrar
            status=SessionStatus.OPEN,  # Siempre OPEN al crear
            created_at=0,  # Se setea automáticamente en prepare_for_create
            updated_at=0,  # Se setea automáticamente en prepare_for_create
            created_by=None,  # Se setea automáticamente en prepare_for_create
            updated_by=None   # Se setea automáticamente en prepare_for_create
        )
        
        # El repository llama prepare_for_create() automáticamente
        created_session = await self.attendance_session_repository.create(session)
        
        # Obtener todos los ClassroomUser del classroom
        classroom_users_query = QueryFilter()
        classroom_users_query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        classroom_users = await self.classroom_user_repository.read(classroom_users_query)
        
        # Crear un registro de Attendance por cada estudiante inscrito
        for classroom_user in classroom_users:
            attendance = Attendance(
                id=None,  # Se genera automáticamente
                classroom_user_id=classroom_user.id,
                attendance_session_id=created_session.id,
                check_in=0,  # Sin check-in inicial
                status=AttendanceStatus.ABSENTEE,  # Todos inician como ausentes
                created_at=0,  # Se setea automáticamente
                updated_at=0,  # Se setea automáticamente
                created_by=None,  # Se setea automáticamente
                updated_by=None   # Se setea automáticamente
            )
            await self.attendance_repository.create(attendance)
        
        return created_session

    async def read(self, query: QueryFilter) -> Tuple[List[AttendanceSession], int]:
        """
        Obtiene sesiones de asistencia con filtros, paginación y ordenamiento
        
        Args:
            query: Filtro de búsqueda con paginación y ordenamiento
            
        Returns:
            Tupla con (lista de sesiones, total de registros)
            
        Example:
            # Listar sesiones de un classroom
            query = QueryFilter()
            query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
            query.set_pagination(limit=50, offset=0)
            sessions, total = await service.read(query)
        """
        # Si no hay ordenamiento, ordenar por fecha de sesión descendente
        if not query.order_by:
            query.set_order("session_date", desc=True)
        
        # Si no hay paginación, usar valores por defecto
        if query.limit is None:
            query.set_pagination(limit=50, offset=0)
        
        # Obtener sesiones con el query
        sessions = await self.attendance_session_repository.read(query)
        
        # Obtener total de registros (sin paginación)
        count_query = QueryFilter()
        count_query.conditions = query.conditions
        count_query.logical_operator = query.logical_operator
        total = await self.attendance_session_repository.count(count_query)
        
        return sessions, total

    async def close_session(self, input_data: CloseSessionInput) -> AttendanceSession:
        """
        Cierra una sesión de asistencia
        
        Validaciones:
        - Usuario autenticado debe tener perfil de profesor
        - Usuario debe ser el profesor asignado al classroom de la sesión
        - Sesión debe existir y estar OPEN
        
        Args:
            input_data: Datos para cerrar la sesión (session_id)
            
        Returns:
            AttendanceSession cerrado
            
        Raises:
            ServiceError: Si no está autenticado, no es profesor, no es el profesor
                         del classroom, sesión no existe o ya está cerrada
        """
        session_id = input_data.session_id
        
        # Obtener user_id del contexto (usuario autenticado)
        user_id = get_current_user_id()
        if not user_id:
            raise UNAUTHORIZED()
        
        # Buscar TeacherProfile del usuario autenticado
        teacher_query = QueryFilter()
        teacher_query.add_condition("user_id", Operator.EQ, FieldKind.UUID, value=user_id)
        teacher_profiles = await self.teacher_profile_repository.read(teacher_query)
        if not teacher_profiles:
            raise USER_NOT_TEACHER(user_id)
        teacher_profile_id = teacher_profiles[0].id
        
        # Obtener sesión existente
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        
        sessions = await self.attendance_session_repository.read(query)
        if not sessions:
            raise SESSION_NOT_FOUND(session_id)
        
        session = sessions[0]
        
        # Validar que esté en status OPEN
        if session.status == SessionStatus.FINISHED:
            raise SESSION_ALREADY_FINISHED(session_id)
        
        # Validar que el usuario sea el profesor del classroom de la sesión
        classroom_query = QueryFilter()
        classroom_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session.classroom_id)
        classrooms = await self.classroom_repository.read(classroom_query)
        if classrooms:
            classroom = classrooms[0]
            if classroom.teacher_id != teacher_profile_id:
                raise TEACHER_NOT_AUTHORIZED(user_id, session.classroom_id)
        
        # Cambiar status y setear end_time
        session.status = SessionStatus.FINISHED
        session.end_time = int(time.time())
        
        # El repository llama prepare_for_update() automáticamente
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        updated_session = await self.attendance_session_repository.update(update_query, session)
        
        return updated_session

    async def check_in_student(self, input_data: CheckInStudentInput) -> Attendance:
        """
        Registra check-in de un estudiante en una sesión activa (solo profesor)
        
        Validaciones:
        - Usuario autenticado es profesor del classroom
        - Sesión existe y está OPEN
        - Registro de attendance existe
        - No tiene check-in previo (check_in == 0)
        
        Args:
            input_data: Datos del check-in (session_id, classroom_user_id)
            
        Returns:
            Attendance actualizado con check-in y status PRESENT
            
        Raises:
            ServiceError: Si no autorizado, sesión no existe/cerrada, 
                         attendance no encontrado, o ya tiene check-in
        """
        session_id = input_data.session_id
        
        # Obtener user_id del contexto (usuario autenticado)
        user_id = get_current_user_id()
        if not user_id:
            raise UNAUTHORIZED()
        
        # Buscar TeacherProfile del usuario autenticado
        teacher_query = QueryFilter()
        teacher_query.add_condition("user_id", Operator.EQ, FieldKind.UUID, value=user_id)
        teacher_profiles = await self.teacher_profile_repository.read(teacher_query)
        if not teacher_profiles:
            raise USER_NOT_TEACHER(user_id)
        teacher_profile_id = teacher_profiles[0].id
        
        # Validar que la sesión exista y esté OPEN
        session_query = QueryFilter()
        session_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        sessions = await self.attendance_session_repository.read(session_query)
        if not sessions:
            raise SESSION_NOT_FOUND(session_id)
        
        session = sessions[0]
        
        if session.status != SessionStatus.OPEN:
            raise SESSION_ALREADY_FINISHED(session_id)
        
        # Validar que el usuario sea el profesor del classroom de la sesión
        classroom_query = QueryFilter()
        classroom_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session.classroom_id)
        classrooms = await self.classroom_repository.read(classroom_query)
        if classrooms:
            classroom = classrooms[0]
            if classroom.teacher_id != teacher_profile_id:
                raise TEACHER_NOT_AUTHORIZED(user_id, session.classroom_id)
        
        # Buscar el registro de Attendance
        attendance_query = QueryFilter()
        attendance_query.add_condition("classroom_user_id", Operator.EQ, FieldKind.UUID, value=input_data.classroom_user_id)
        attendance_query.add_condition("attendance_session_id", Operator.EQ, FieldKind.UUID, value=session_id)
        attendance_query.set_logical_operator("AND")
        
        attendances = await self.attendance_repository.read(attendance_query)
        if not attendances:
            raise ATTENDANCE_NOT_FOUND(input_data.classroom_user_id, session_id)
        
        attendance = attendances[0]
        
        # Validar que no tenga check-in previo
        if attendance.check_in != 0:
            raise STUDENT_ALREADY_CHECKED_IN(input_data.classroom_user_id)
        
        # Actualizar check-in y status
        attendance.check_in = int(time.time())
        attendance.status = AttendanceStatus.PRESENT
        
        # Actualizar en la base de datos
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=attendance.id)
        updated_attendance = await self.attendance_repository.update(update_query, attendance)
        
        return updated_attendance

    async def justify_absence(self, input_data: JustifyAbsenceInput) -> Attendance:
        """
        Justifica ausencia de un estudiante (solo profesor)
        
        Validaciones:
        - Usuario autenticado es profesor del classroom
        - Sesión existe
        - Registro de attendance existe
        - Status actual es ABSENTEE
        
        Args:
            input_data: Datos de justificación (session_id, classroom_user_id)
            
        Returns:
            Attendance actualizado con status JUSTIFIED
            
        Raises:
            ServiceError: Si no autorizado, sesión no existe, 
                         attendance no encontrado, o ya está justificado
        """
        session_id = input_data.session_id
        
        # Obtener user_id del contexto (usuario autenticado)
        user_id = get_current_user_id()
        if not user_id:
            raise UNAUTHORIZED()
        
        # Buscar TeacherProfile del usuario autenticado
        teacher_query = QueryFilter()
        teacher_query.add_condition("user_id", Operator.EQ, FieldKind.UUID, value=user_id)
        teacher_profiles = await self.teacher_profile_repository.read(teacher_query)
        if not teacher_profiles:
            raise USER_NOT_TEACHER(user_id)
        teacher_profile_id = teacher_profiles[0].id
        
        # Validar que la sesión exista
        session_query = QueryFilter()
        session_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        sessions = await self.attendance_session_repository.read(session_query)
        if not sessions:
            raise SESSION_NOT_FOUND(session_id)
        
        session = sessions[0]
        
        # Validar que el usuario sea el profesor del classroom de la sesión
        classroom_query = QueryFilter()
        classroom_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session.classroom_id)
        classrooms = await self.classroom_repository.read(classroom_query)
        if classrooms:
            classroom = classrooms[0]
            if classroom.teacher_id != teacher_profile_id:
                raise TEACHER_NOT_AUTHORIZED(user_id, session.classroom_id)
        
        # Buscar el registro de Attendance
        attendance_query = QueryFilter()
        attendance_query.add_condition("classroom_user_id", Operator.EQ, FieldKind.UUID, value=input_data.classroom_user_id)
        attendance_query.add_condition("attendance_session_id", Operator.EQ, FieldKind.UUID, value=session_id)
        attendance_query.set_logical_operator("AND")
        
        attendances = await self.attendance_repository.read(attendance_query)
        if not attendances:
            raise ATTENDANCE_NOT_FOUND(input_data.classroom_user_id, session_id)
        
        attendance = attendances[0]
        
        # Validar que el status sea ABSENTEE
        if attendance.status == AttendanceStatus.JUSTIFIED:
            raise ATTENDANCE_ALREADY_JUSTIFIED(input_data.classroom_user_id)
        
        # Actualizar status a JUSTIFIED
        attendance.status = AttendanceStatus.JUSTIFIED
        
        # Actualizar en la base de datos
        update_query = QueryFilter()
        update_query.add_condition("id", Operator.EQ, FieldKind.UUID, value=attendance.id)
        updated_attendance = await self.attendance_repository.update(update_query, attendance)
        
        return updated_attendance
