"""SQLAlchemy ORM Tables"""

from infrastructure.orm.base import Base
from infrastructure.orm.user_table import UserTable
from infrastructure.orm.rol_table import RolTable
from infrastructure.orm.classroom_table import ClassroomTable
from infrastructure.orm.course_class_table import CourseClassTable
from infrastructure.orm.classroom_user_table import ClassroomUserTable
from infrastructure.orm.attendance_session_table import AttendanceSessionTable
from infrastructure.orm.attendance_table import AttendanceTable
from infrastructure.orm.registration_token_table import RegistrationTokenTable
from infrastructure.orm.session_delegation_table import SessionDelegationTable
from infrastructure.orm.teacher_profile_table import TeacherProfileTable
from infrastructure.orm.schedule_table import ScheduleTable
from infrastructure.orm.degree_table import DegreeTable
from infrastructure.orm.permissions_table import PermissionsTable
from infrastructure.orm.rol_permissions_table import RolPermissionsTable

__all__ = [
    "Base",
    "UserTable",
    "RolTable",
    "ClassroomTable",
    "CourseClassTable",
    "ClassroomUserTable",
    "AttendanceSessionTable",
    "AttendanceTable",
    "RegistrationTokenTable",
    "SessionDelegationTable",
    "TeacherProfileTable",
    "ScheduleTable",
    "DegreeTable",
    "PermissionsTable",
    "RolPermissionsTable",
]
