"""
Auth Middleware - Middleware de autenticación

Valida que el usuario esté autenticado antes de acceder a recursos protegidos.
"""

from typing import Callable, Dict

from fastapi import Request, Response, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from api.responses import ErrorData, StandardResponse
from config.services_factory import create_session_repository, create_user_repository
from services.auth.auth_service import AuthService
from services.auth.session_manager import SessionManager

# Configuración de rutas: True = Pública, False = Protegida
ROUTES_CONFIG: Dict[str, bool] = {
    # Sistema
    "/": True,
    "/docs": True,
    "/openapi.json": True,
    "/redoc": True,
    
    # Auth (solo login es público)
    "/api/auth/login": True,
    "/api/auth/logout": False,
    "/api/auth/me": False,
    
    # Roles
    "/api/roles": False,
    "/api/roles/{id}": False,
    
    # Users
    "/api/users": False,
    "/api/users/{id}": False,
    
    # Attendance Sessions
    "/api/attendance-sessions": False,
    "/api/attendance-sessions/{id}": False,
    
    # Classrooms
    "/api/classrooms": False,
    "/api/classrooms/{id}": False,
    
    # Classroom Users
    "/api/classroom-users": False,
    "/api/classroom-users/{id}": False,
    
    # Course Classes
    "/api/course-classes": False,
    "/api/course-classes/{id}": False,
    
    # Degrees
    "/api/degrees": False,
    "/api/degrees/{id}": False,
    
    # Permissions
    "/api/permissions": False,
    "/api/permissions/{id}": False,
    
    # Registration Tokens
    "/api/registration-tokens": False,
    "/api/registration-tokens/{id}": False,
    
    # Rol Permissions
    "/api/rol-permissions": False,
    "/api/rol-permissions/{id}": False,
    
    # Schedules
    "/api/schedules": False,
    "/api/schedules/{id}": False,
    
    # Session Delegations
    "/api/session-delegations": False,
    "/api/session-delegations/{id}": False,
    
    # Teacher Profiles
    "/api/teacher-profiles": False,
    "/api/teacher-profiles/{id}": False,
}


class AuthMiddleware(BaseHTTPMiddleware):
    """
    Middleware de autenticación
    
    Intercepta todas las requests y valida que el usuario esté autenticado
    antes de permitir acceso a recursos protegidos.
    """
    
    COOKIE_NAME = "session_token"
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """
        Procesa cada request validando autenticación
        
        Args:
            request: Request HTTP
            call_next: Siguiente handler en la cadena
            
        Returns:
            Response HTTP
        """
        is_public = self._is_public_route(request.url.path)
        # Verificar si es una ruta pública
        if is_public:
            return await call_next(request)
        
        # Obtener session token de la cookie
        session_token = request.cookies.get(self.COOKIE_NAME)
        
        if not session_token:
            return self._unauthorized_response("No autenticado")
        
        # Validar sesión
        try:
            # Crear servicios para validar sesión
            async with request.app.state.db_session_factory() as db:
                session_repo = create_session_repository(db)
                user_repo = create_user_repository(db)
                session_manager = SessionManager(session_repo)
                auth_service = AuthService(user_repo, session_manager)
                
                # Validar sesión y obtener usuario
                user = await auth_service.get_current_user(session_token)
                
                # Guardar usuario en request.state para que esté disponible en los endpoints
                request.state.current_user = user
                
                # Guardar user_id en contextvars para acceso global en este request
                from domain.context import set_current_user_id
                set_current_user_id(user.id)
                
        except Exception as e:
            return self._unauthorized_response(f"Sesión inválida: {str(e)}")
        
        # Continuar con la request
        return await call_next(request)
    
    def _is_public_route(self, path: str) -> bool:
        """
        Verifica si una ruta es pública
        
        Args:
            path: Path de la URL
            
        Returns:
            True si la ruta es pública, False si es protegida
        """
        # Verificar coincidencia exacta
        if path in ROUTES_CONFIG:
            return ROUTES_CONFIG[path]
        
        # Verificar rutas con parámetros (ej: /api/users/123 -> /api/users/{id})
        # Intentar matchear con patrones de rutas
        for route_pattern, is_public in ROUTES_CONFIG.items():
            if self._match_route_pattern(path, route_pattern):
                return is_public
        
        # Por defecto, las rutas no definidas son protegidas (seguro por defecto)
        return False
    
    def _match_route_pattern(self, path: str, pattern: str) -> bool:
        """
        Verifica si un path coincide con un patrón de ruta
        
        Args:
            path: Path real (ej: /api/users/123)
            pattern: Patrón de ruta (ej: /api/users/{id})
            
        Returns:
            True si coincide
        """
        # Si no hay parámetros, debe ser coincidencia exacta
        if "{" not in pattern:
            return path == pattern
        
        # Dividir en segmentos
        path_parts = path.split("/")
        pattern_parts = pattern.split("/")
        
        # Deben tener la misma cantidad de segmentos
        if len(path_parts) != len(pattern_parts):
            return False
        
        # Comparar cada segmento
        for path_part, pattern_part in zip(path_parts, pattern_parts):
            # Si es un parámetro ({id}, {name}, etc), aceptar cualquier valor
            if pattern_part.startswith("{") and pattern_part.endswith("}"):
                continue
            # Si no es parámetro, debe coincidir exactamente
            if path_part != pattern_part:
                return False
        
        return True
    
    def _unauthorized_response(self, detail: str) -> JSONResponse:
        """
        Genera respuesta de no autorizado usando StandardResponse
        
        Args:
            detail: Detalle del error
            
        Returns:
            JSONResponse con error 401
        """
        response = StandardResponse(
            success=False,
            data=None,
            error=ErrorData(
                error="Unauthorized",
                detail=detail,
                code="UNAUTHORIZED",
                message="Acceso no autorizado"
            )
        )
        
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=response.model_dump()
        )
