import uuid
from datetime import date, datetime, time
from typing import List, Optional

from pydantic import BaseModel, EmailStr, Field


# --- ENTIDAD: ROLPERMISSIONS (Asociación de Permisos a Roles) ---
class CreateRolPermissionsInput(BaseModel):
    """lo que se le envia para asignarle permisos a un rol"""
    rol_id: uuid.UUID = Field(..., description="ID del Rol al que se le asignará el permiso")
    permissions_id: uuid.UUID = Field(..., description="ID del Permiso que se va a asignar")


class UpdateRolPermissionsInput(BaseModel):
    """lo que se le envia para actualizarle permisos a un rol"""
    rol_id: uuid.UUID = Field(..., description="ID del Rol al que se le asignará el permiso")
    permissions_id: uuid.UUID = Field(..., description="ID del Permiso que se va a asignar")


class ReadRolPermissionsInput(BaseModel):
    """Lo que la API devuelve para confirmar la asociación"""
    id: uuid.UUID = Field(..., description="ID único de la asociación")
    rol_id: uuid.UUID = Field(..., description="ID del Rol asociado")
    permissions_id: uuid.UUID = Field(..., description="ID del Permiso asociado")

    class Config:
        from_attributes = True
