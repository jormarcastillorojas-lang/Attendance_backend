"""
Auth Routes

Endpoints para autenticación de usuarios.
"""

from typing import Optional

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response, status

from api.dependencies import get_auth_service
from api.responses import ErrorData, StandardResponse
from models.user import User
from services.auth.auth_input import LoginInput, LogoutInput, UserAuthInfo
from services.auth.auth_service import AuthService

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

COOKIE_NAME = "session_token"


async def _get_current_user(
    session_token: Optional[str] = Cookie(None, alias=COOKIE_NAME),
    service: AuthService = Depends(get_auth_service)
) -> User:
    """
    Dependency privada para obtener usuario autenticado
    Usar en endpoints protegidos
    
    Raises:
        HTTPException: 401 si no está autenticado o sesión inválida
    """
    if not session_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No autenticado"
        )
    
    try:
        user = await service.get_current_user(session_token)
        return user
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión inválida o expirada"
        )


async def _get_optional_user(
    session_token: Optional[str] = Cookie(None, alias=COOKIE_NAME),
    service: AuthService = Depends(get_auth_service)
) -> Optional[User]:
    """
    Dependency privada para obtener usuario si está autenticado (opcional)
    Retorna None si no hay sesión
    """
    if not session_token:
        return None
    
    try:
        user = await service.get_current_user(session_token)
        return user
    except Exception:
        return None


@router.post("/login", response_model=StandardResponse[UserAuthInfo])
async def login(
    input: LoginInput,
    response: Response,
    service: AuthService = Depends(get_auth_service)
):
    """
    Autenticar usuario y crear sesión
    
    Args:
        input: Credenciales de login (email y password)
        response: Response de FastAPI para establecer cookie
        service: Servicio de autenticación (inyectado)
        
    Returns:
        StandardResponse con información del usuario autenticado
    """
    try:
        session = await service.login(input)
        user = await service.get_current_user(session.session_token)
        
        # Establecer cookie HTTP-only
        response.set_cookie(
            key=COOKIE_NAME,
            value=session.session_token,
            httponly=True,
            samesite="lax"
        )
        
        return StandardResponse(
            success=True,
            data=UserAuthInfo(
                id=user.id,
                email=user.email,
                first_name=user.first_name,
                last_name=user.last_name,
                rol_id=user.rol_id
            )
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            error=ErrorData(
                error="AuthenticationError",
                detail=str(e),
                code="AUTH_FAILED",
                message="Error al autenticar usuario"
            )
        )


@router.post("/logout", response_model=StandardResponse[dict])
async def logout(
    input: LogoutInput,
    request: Request,
    response: Response,
    service: AuthService = Depends(get_auth_service)
):
    """
    Cerrar sesión y eliminar cookie
    
    Args:
        input: Input de logout (vacío, para consistencia del patrón)
        request: Request de FastAPI para obtener cookie
        response: Response de FastAPI para eliminar cookie
        service: Servicio de autenticación (inyectado)
        
    Returns:
        StandardResponse con mensaje de confirmación
        
    Note:
        El session_token se obtiene automáticamente de la cookie HTTP-only en tiempo de ejecución.
        El input está vacío pero se incluye para mantener consistencia en la API.
    """
    try:
        # Obtener token de la cookie en tiempo de ejecución
        session_token = request.cookies.get(COOKIE_NAME)
        
        if session_token:
            await service.logout(input, session_token)
        
        response.delete_cookie(key=COOKIE_NAME)
        
        return StandardResponse(
            success=True,
            data={"message": "Sesión cerrada exitosamente"}
        )
    except Exception as e:
        return StandardResponse(
            success=False,
            error=ErrorData(
                error="LogoutError",
                detail=str(e),
                code="LOGOUT_FAILED",
                message="Error al cerrar sesión"
            )
        )


@router.get("/me", response_model=StandardResponse[UserAuthInfo])
async def get_current_user_info(
    current_user: User = Depends(_get_current_user)
):
    """
    Obtener información del usuario autenticado
    
    Args:
        current_user: Usuario actual (inyectado desde cookie)
        
    Returns:
        StandardResponse con información del usuario
    """
    return StandardResponse(
        success=True,
        data=UserAuthInfo(
            id=current_user.id,
            email=current_user.email,
            first_name=current_user.first_name,
            last_name=current_user.last_name,
            rol_id=current_user.rol_id
        )
    )
