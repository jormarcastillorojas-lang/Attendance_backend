"""
API Routes

Router principal que agrupa todas las rutas de la API.
"""

from fastapi import APIRouter
from .rol_routes import router as rol_router
from .user_routes import router as user_router
from .attendance_session_routes import router as attendance_session_router
from .attendance_routes import router as attendance_router
from .classroom_routes import router as classroom_router
from .classroom_user_routes import router as classroom_user_router
from .course_class_routes import router as course_class_router
from .degree_routes import router as degree_router
from .permission_routes import router as permission_router
from .registration_token_routes import router as registration_token_router
from .rol_permissions_routes import router as rol_permissions_router
from .schedule_routes import router as schedule_router
from .session_delegation_routes import router as session_delegation_router
from .teacher_profile_routes import router as teacher_profile_router
from .auth_routes import router as auth_router

api_router = APIRouter()

# Incluir todos los routers
api_router.include_router(auth_router)
api_router.include_router(rol_router)
api_router.include_router(user_router)
api_router.include_router(attendance_router)
api_router.include_router(attendance_session_router)
api_router.include_router(classroom_router)
api_router.include_router(classroom_user_router)
api_router.include_router(course_class_router)
api_router.include_router(degree_router)
api_router.include_router(permission_router)
api_router.include_router(registration_token_router)
api_router.include_router(rol_permissions_router)
api_router.include_router(schedule_router)
api_router.include_router(session_delegation_router)
api_router.include_router(teacher_profile_router)
