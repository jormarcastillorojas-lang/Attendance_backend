"""
API Dependencies

Dependency injection para servicios y base de datos.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from config.services_factory import (
    create_attendance_repository,
    create_attendance_session_repository,
    create_classroom_repository,
    create_classroom_user_repository,
    create_course_class_repository,
    create_degree_repository,
    create_permission_repository,
    create_registration_token_repository,
    create_rol_permissions_repository,
    create_rol_repository,
    create_schedule_repository,
    create_session_delegation_repository,
    create_session_repository,
    create_teacher_profile_repository,
    create_user_repository,
)
from infrastructure.database.session import get_db
from services.attendance.attendance_service import AttendanceService
from services.attendance_session.attendance_session_service import (
    AttendanceSessionService,
)
from services.auth.auth_service import AuthService
from services.auth.session_manager import SessionManager
from services.classroom.classroom_service import ClassroomService
from services.classroom_user.classroom_user_service import ClassroomUserService
from services.course_class.course_class_service import CourseClassService
from services.degree.degree_service import DegreeService
from services.permission.permission_service import PermissionService
from services.registration_token.registration_token_service import (
    RegistrationTokenService,
)
from services.rol.rol_service import RolService
from services.rol_permissions.rol_permissions_service import RolPermissionsService
from services.schedule.schedule_service import ScheduleService
from services.session_delegation.session_delegation_service import (
    SessionDelegationService,
)
from services.teacher_profile.teacher_profile_service import TeacherProfileService
from services.user.user_service import UserService


async def get_rol_service(
    db: AsyncSession = Depends(get_db)
) -> RolService:
    """Dependency para obtener RolService"""
    repo = create_rol_repository(db)
    return RolService(repo)


async def get_user_service(
    db: AsyncSession = Depends(get_db)
) -> UserService:
    """Dependency para obtener UserService"""
    user_repo = create_user_repository(db)
    rol_repo = create_rol_repository(db)
    return UserService(
        user_repository=user_repo,
        rol_repository=rol_repo
    )


async def get_attendance_session_service(
    db: AsyncSession = Depends(get_db)
) -> AttendanceSessionService:
    """Dependency para obtener AttendanceSessionService"""
    attendance_session_repo = create_attendance_session_repository(db)
    classroom_repo = create_classroom_repository(db)
    teacher_profile_repo = create_teacher_profile_repository(db)
    classroom_user_repo = create_classroom_user_repository(db)
    attendance_repo = create_attendance_repository(db)
    return AttendanceSessionService(
        attendance_session_repository=attendance_session_repo,
        classroom_repository=classroom_repo,
        teacher_profile_repository=teacher_profile_repo,
        classroom_user_repository=classroom_user_repo,
        attendance_repository=attendance_repo
    )


async def get_classroom_service(
    db: AsyncSession = Depends(get_db)
) -> ClassroomService:
    """Dependency para obtener ClassroomService"""
    repo = create_classroom_repository(db)
    teacher_repo = create_teacher_profile_repository(db)
    course_class_repo = create_course_class_repository(db)    
    return ClassroomService(
        classroom_repository=repo,
        course_class_repository=course_class_repo,
        teacher_profile_repository=teacher_repo,
    )


async def get_classroom_user_service(
    db: AsyncSession = Depends(get_db)
) -> ClassroomUserService:
    """Dependency para obtener ClassroomUserService"""
    classroom_user_repo = create_classroom_user_repository(db)
    user_repo = create_user_repository(db)
    classroom_repo = create_classroom_repository(db)
    return ClassroomUserService(
        classroom_user_repository=classroom_user_repo,
        user_repository=user_repo,
        classroom_repository=classroom_repo
    )


async def get_course_class_service(
    db: AsyncSession = Depends(get_db)
) -> CourseClassService:
    """Dependency para obtener CourseClassService"""
    repo = create_course_class_repository(db)
    return CourseClassService(repo)


async def get_degree_service(
    db: AsyncSession = Depends(get_db)
) -> DegreeService:
    """Dependency para obtener DegreeService"""
    repo = create_degree_repository(db)
    return DegreeService(repo)


async def get_permission_service(
    db: AsyncSession = Depends(get_db)
) -> PermissionService:
    """Dependency para obtener PermissionService"""
    repo = create_permission_repository(db)
    return PermissionService(repo)


async def get_registration_token_service(
    db: AsyncSession = Depends(get_db)
) -> RegistrationTokenService:
    """Dependency para obtener RegistrationTokenService"""
    repo = create_registration_token_repository(db)
    return RegistrationTokenService(repo)


async def get_rol_permissions_service(
    db: AsyncSession = Depends(get_db)
) -> RolPermissionsService:
    """Dependency para obtener RolPermissionsService"""
    repo = create_rol_permissions_repository(db)
    return RolPermissionsService(repo)


async def get_schedule_service(
    db: AsyncSession = Depends(get_db)
) -> ScheduleService:
    """Dependency para obtener ScheduleService"""
    repo = create_schedule_repository(db)
    return ScheduleService(repo)


async def get_session_delegation_service(
    db: AsyncSession = Depends(get_db)
) -> SessionDelegationService:
    """Dependency para obtener SessionDelegationService"""
    repo = create_session_delegation_repository(db)
    return SessionDelegationService(repo)


async def get_teacher_profile_service(
    db: AsyncSession = Depends(get_db)
) -> TeacherProfileService:
    """Dependency para obtener TeacherProfileService"""
    teacher_profile_repo = create_teacher_profile_repository(db)
    user_repo = create_user_repository(db)
    degree_repo = create_degree_repository(db)
    return TeacherProfileService(
        teacher_profile_repository=teacher_profile_repo,
        user_repository=user_repo,
        degree_repository=degree_repo
    )


async def get_auth_service(
    db: AsyncSession = Depends(get_db)
) -> AuthService:
    """Dependency para obtener AuthService"""
    user_repo = create_user_repository(db)
    session_repo = create_session_repository(db)
    session_manager = SessionManager(session_repo)
    return AuthService(user_repo, session_manager)

async def get_attendance_service(
    db: AsyncSession = Depends(get_db)
) -> AttendanceService:
    """Dependency para obtener AttendanceService"""
    attendance_repo = create_attendance_repository(db)
    return AttendanceService(attendance_repository=attendance_repo)
