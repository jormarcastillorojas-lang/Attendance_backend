import uuid
from datetime import datetime, time, date
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr


# --- ENTIDAD: PERMISSIONS (Acciones del sistema) ---

class CreatePermissionInput(BaseModel):
    """Lo que el administrador envía para registrar una nueva acción/permiso"""
    name: str = Field(..., min_length=3, max_length=100, description="Nombre técnico del permiso, ej: 'user:delete' o 'course:edit'")


class UpdatePermissionInput(BaseModel):
    """Para modificar el nombre de un permiso existente"""
    name: Optional[str] = Field(None, min_length=3, max_length=100, description="Nuevo nombre técnico para el permiso")


class ReadPermissionInput(BaseModel):
    """Lo que devuelve la API al consultar el catálogo de permisos"""
    id: uuid.UUID = Field(..., description="ID único del permiso")
    name: str = Field(..., description="Nombre técnico del permiso")
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de última actualización (Unix)")

    class Config:
        from_attributes = True
