import uuid
from datetime import datetime, time, date
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr

# --- ENTIDAD: ROL (Roles de Usuario) ---
class CreateRolInput(BaseModel):
    """Lo que el administrador envía para crear un nuevo rol"""
    name: str = Field(..., min_length=3, max_length=50, description="Nombre del rol: Administrador, Profesor, etc.")


class UpdateRolInput(BaseModel):
    """Lo que se envía para editar un rol existente"""
    name: Optional[str] = Field(None, min_length=3, max_length=50, description="Nuevo nombre para el rol")
        

class ReadRolInput(BaseModel):
    """Lo que la API devuelve al listar o consultar roles"""
    id: uuid.UUID = Field(..., description="ID único del rol")
    name: str = Field(..., description="Nombre del rol")
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de última actualización (Unix)")

    class Config:
        from_attributes = True
