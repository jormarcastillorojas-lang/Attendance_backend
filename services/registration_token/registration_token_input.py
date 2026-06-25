import uuid
from typing import Optional

from pydantic import BaseModel, Field

from models.registration_token import TokenStatus


class CreateRegistrationTokenInput(BaseModel):
    """Lo que el administrador envía para generar un token de invitación"""
    rol_id: uuid.UUID = Field(..., description="ID del rol que se asignará al nuevo usuario")
    token_value: str = Field(..., min_length=8) 
    expires_at: int = Field(..., description="Timestamp de expiración")


class UpdateRegistrationTokenInput(BaseModel):
    """Para que el administrador pueda revocar un token manualmente"""
    status: Optional[TokenStatus] = Field(None, description="Nuevo estado del token (ej. 'revoked' o 'expired')")


class ReadRegistrationTokenInput(BaseModel):
    """Para listar tokens de registro"""
    id: uuid.UUID = Field(...)
    rol_id: uuid.UUID = Field(...)
    token_value: str = Field(...)
    status: TokenStatus = Field(...)
    created_at: int = Field(..., description="Timestamp de creación")
    updated_at: int = Field(..., description="Timestamp de actualización")
    expires_at: int = Field(...)
    user_id: Optional[uuid.UUID] = Field(None, description="ID del usuario creado una vez se canjeó el token")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True
