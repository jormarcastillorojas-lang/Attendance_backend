"""
Services Factory - Factory functions para crear servicios

Maneja la creación de servicios con sus dependencias inyectadas.
"""

from typing import Type, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from domain.entities.entity import Entity
from infrastructure.orm.attendance_session_table import AttendanceSessionTable
from infrastructure.orm.session_table import SessionTable
from infrastructure.orm.attendance_table import AttendanceTable
from infrastructure.orm.base import Base
from infrastructure.orm.classroom_table import ClassroomTable
from infrastructure.orm.classroom_user_table import ClassroomUserTable
from infrastructure.orm.course_class_table import CourseClassTable
from infrastructure.orm.degree_table import DegreeTable
from infrastructure.orm.permissions_table import PermissionsTable
from infrastructure.orm.registration_token_table import RegistrationTokenTable
from infrastructure.orm.rol_permissions_table import RolPermissionsTable
from infrastructure.orm.rol_table import RolTable
from infrastructure.orm.schedule_table import ScheduleTable
from infrastructure.orm.session_delegation_table import SessionDelegationTable
from infrastructure.orm.teacher_profile_table import TeacherProfileTable

# Importar todas las tablas
from infrastructure.orm.user_table import UserTable

# Importar repositorio
from infrastructure.repositories.sqlalchemy.sqlalchemy_repository import (
    SQLAlchemyRepository,
)
from models.attendance import Attendance
from models.attendance_session import AttendanceSession
from models.classroom import Classroom
from models.classroom_user import ClassroomUser
from models.course_class import CourseClass
from models.degree import Degree
from models.permissions import Permission
from models.registration_token import RegistrationToken
from models.rol import Rol
from models.rol_permissions import RolPermissions
from models.schedule import Schedule
from models.session_delegation import SessionDelegation
from models.session import Session
from models.teacher_profile import TeacherProfile

# Importar todas las entidades
from models.user import User

T = TypeVar('T', bound=Entity)
M = TypeVar('M', bound=Base)


def _create_repository(
    session: AsyncSession,
    entity_class: Type[T],
    table_class: Type[M]
) -> SQLAlchemyRepository[T, M]:
    """
    Factory genérico para crear repositorios

    Args:
        session: Sesión de base de datos
        entity_class: Clase de entidad de dominio
        table_class: Clase de tabla SQLAlchemy

    Returns:
        Repositorio configurado
    """
    return SQLAlchemyRepository(
        session=session,
        entity_class=entity_class,
        table_class=table_class
    )


# Factory functions específicas por entidad

def create_user_repository(session: AsyncSession) -> SQLAlchemyRepository[User, UserTable]:
    """Crea repositorio de User"""
    return _create_repository(session, User, UserTable)


def create_rol_repository(session: AsyncSession) -> SQLAlchemyRepository[Rol, RolTable]:
    """Crea repositorio de Rol"""
    return _create_repository(session, Rol, RolTable)


def create_classroom_repository(session: AsyncSession) -> SQLAlchemyRepository[Classroom, ClassroomTable]:
    """Crea repositorio de Classroom"""
    return _create_repository(session, Classroom, ClassroomTable)


def create_course_class_repository(session: AsyncSession) -> SQLAlchemyRepository[CourseClass, CourseClassTable]:
    """Crea repositorio de CourseClass"""
    return _create_repository(session, CourseClass, CourseClassTable)


def create_classroom_user_repository(session: AsyncSession) -> SQLAlchemyRepository[ClassroomUser, ClassroomUserTable]:
    """Crea repositorio de ClassroomUser"""
    return _create_repository(session, ClassroomUser, ClassroomUserTable)


def create_attendance_session_repository(session: AsyncSession) -> SQLAlchemyRepository[AttendanceSession, AttendanceSessionTable]:
    """Crea repositorio de AttendanceSession"""
    return _create_repository(session, AttendanceSession, AttendanceSessionTable)


def create_attendance_repository(session: AsyncSession) -> SQLAlchemyRepository[Attendance, AttendanceTable]:
    """Crea repositorio de Attendance"""
    return _create_repository(session, Attendance, AttendanceTable)


def create_registration_token_repository(session: AsyncSession) -> SQLAlchemyRepository[RegistrationToken, RegistrationTokenTable]:
    """Crea repositorio de RegistrationToken"""
    return _create_repository(session, RegistrationToken, RegistrationTokenTable)


def create_session_delegation_repository(session: AsyncSession) -> SQLAlchemyRepository[SessionDelegation, SessionDelegationTable]:
    """Crea repositorio de SessionDelegation"""
    return _create_repository(session, SessionDelegation, SessionDelegationTable)


def create_teacher_profile_repository(session: AsyncSession) -> SQLAlchemyRepository[TeacherProfile, TeacherProfileTable]:
    """Crea repositorio de TeacherProfile"""
    return _create_repository(session, TeacherProfile, TeacherProfileTable)


def create_schedule_repository(session: AsyncSession) -> SQLAlchemyRepository[Schedule, ScheduleTable]:
    """Crea repositorio de Schedule"""
    return _create_repository(session, Schedule, ScheduleTable)


def create_degree_repository(session: AsyncSession) -> SQLAlchemyRepository[Degree, DegreeTable]:
    """Crea repositorio de Degree"""
    return _create_repository(session, Degree, DegreeTable)


def create_permission_repository(session: AsyncSession) -> SQLAlchemyRepository[Permission, PermissionsTable]:
    """Crea repositorio de Permission"""
    return _create_repository(session, Permission, PermissionsTable)


def create_permissions_repository(session: AsyncSession) -> SQLAlchemyRepository[Permission, PermissionsTable]:
    """Crea repositorio de Permissions (alias para compatibilidad)"""
    return create_permission_repository(session)


def create_rol_permissions_repository(session: AsyncSession) -> SQLAlchemyRepository[RolPermissions, RolPermissionsTable]:
    """Crea repositorio de RolPermissions"""
    from infrastructure.orm.session_table import SessionTable
    return _create_repository(session, Session, SessionTable)

def create_session_repository(session: AsyncSession) -> SQLAlchemyRepository[Session, SessionTable]:
    """Crea repositorio de Session"""
    return _create_repository(session, Session, SessionTable)
