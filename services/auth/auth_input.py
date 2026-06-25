"""
Auth Input Models - DTOs para autenticación

Modelos Pydantic para entrada y salida de datos de autenticación.
"""

import uuid

from pydantic import BaseModel, EmailStr


class LoginInput(BaseModel):
    """
    Credenciales de login
    
    Attributes:
        email: Email del usuario
        password: Contraseña en texto plano (será verificada con bcrypt)
    """
    email: EmailStr
    password: str


class LogoutInput(BaseModel):
    """
    Input para logout (vacío, el token se obtiene de la cookie)
    
    Este input existe para mantener consistencia en el patrón de la API.
    El session_token se obtiene automáticamente de la cookie HTTP-only.
    """
    pass


class UserAuthInfo(BaseModel):
    """
    Información del usuario autenticado
    
    Attributes:
        id: ID del usuario
        email: Email del usuario
        first_name: Nombre del usuario
        last_name: Apellido del usuario
        rol_id: ID del rol asignado
    """
    id: uuid.UUID
    email: str
    first_name: str
    last_name: str
    rol_id: uuid.UUID
