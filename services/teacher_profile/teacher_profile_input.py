import uuid
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

# --- ENTIDAD: TEACHERPROFILE (Datos académicos del profesor) ---

class CreateTeacherProfileInput(BaseModel):
    """Lo que se envía para completar el perfil de un profesor"""
    user_id: uuid.UUID = Field(..., description="ID del usuario (FK de la tabla User)")
    degree_id: uuid.UUID = Field(..., description="ID del título académico (FK de la tabla Degree)")
    specialization: Dict[str, Any] = Field(
        None, 
        description="Diccionario JSON con datos específicos de especialización"
    )


class UpdateTeacherProfileInput(BaseModel):
    """Para que el profesor o admin actualice su especialización o carrera"""
    degree_id: Optional[uuid.UUID] = Field(None, description="Nuevo ID del título académico")
    specialization: Optional[Dict[str, Any]] = Field(None, description="Actualización de datos de especialización")


class ReadTeacherProfileInput(BaseModel):
    """Lo que devuelve la API al consultar el perfil de un profesor"""
    id: uuid.UUID = Field(..., description="ID único del perfil de profesor")
    user_id: uuid.UUID = Field(...)
    degree_id: uuid.UUID = Field(...)
    specialization: Dict[str, Any] = Field(...)
    created_at: int = Field(..., description="Timestamp de creación")
    updated_at: int = Field(..., description="Timestamp de última actualización")

    class Config:
        from_attributes = True
