"""
Models - Entidades Concretas del Dominio

Este módulo contiene todas las entidades de negocio del sistema.
"""

from models.attendance import Attendance
from models.attendance_session import AttendanceSession
from models.classroom import Classroom
from models.classroom_user import ClassroomUser
from models.course_class import CourseClass
from models.degree import Degree
from models.enums import (
    AttendanceStatus,
    ClassroomStatus,
    DelegationStatus,
    SessionStatus,
    TokenStatus,
)
from models.permissions import Permission
from models.registration_token import RegistrationToken
from models.rol import Rol
from models.rol_permissions import RolPermissions
from models.schedule import Schedule
from models.session_delegation import SessionDelegation
from models.teacher_profile import TeacherProfile
from models.user import User

__all__ = [
    # Enums
    "ClassroomStatus",
    "AttendanceStatus",
    "SessionStatus",
    "TokenStatus",
    "DelegationStatus",
    # Core entities
    "User",
    "Rol",
    # Classroom entities
    "Classroom",
    "CourseClass",
    "ClassroomUser",
    # Session entities
    "AttendanceSession",
    "Attendance",
    # Token and delegation
    "RegistrationToken",
    "SessionDelegation",
    # Teacher entities
    "TeacherProfile",
    "Degree",
    # Schedule
    "Schedule",
    # Permissions
    "Permission",
    "RolPermissions",
]
