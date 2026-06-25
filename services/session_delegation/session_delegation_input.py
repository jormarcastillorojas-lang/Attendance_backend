import uuid
from typing import Optional

from pydantic import BaseModel, Field

from models.session_delegation import DelegationStatus


class CreateSessionDelegationInput(BaseModel):
    """Lo que el profesor envía para delegar el control de asistencia"""
    attendance_session_id: uuid.UUID = Field(..., description="ID de la sesión de clase (FK)")
    user_id: uuid.UUID = Field(..., description="ID del estudiante que recibe el permiso (FK)")
    auth_token: str = Field(..., min_length=6, description="Token único de validación para el alumno")
    status: DelegationStatus = Field(default=DelegationStatus.PENDING, description="Estado inicial de la delegación")


class UpdateSessionDelegationInput(BaseModel):
    """Para revocar la delegación o actualizar el estado si el estudiante ya la usó"""
    status: Optional[DelegationStatus] = Field(None, description="Nuevo estado (ej. REVOKED o COMPLETED)")


class ReadSessionDelegationInput(BaseModel):
    """Para listar quién tiene permisos delegados en una sesión"""
    id: uuid.UUID = Field(...)
    attendance_session_id: uuid.UUID = Field(...)
    user_id: uuid.UUID = Field(...)
    status: DelegationStatus = Field(...)
    created_at: int = Field(..., description="Timestamp de creación")
    updated_at: int = Field(..., description="Timestamp de última actualización")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True
