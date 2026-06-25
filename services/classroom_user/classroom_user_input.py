import uuid
from typing import Optional

from pydantic import BaseModel, Field


class CreateClassroomUserInput(BaseModel):
    """Lo que el coordinador envía para inscribir a un usuario en una clase"""
    user_id: uuid.UUID = Field(..., description="ID del usuario")
    classroom_id: uuid.UUID = Field(..., description="ID de la instancia de clase (Sección)")


class UpdateClassroomUserInput(BaseModel):
    """Para actualizar la inscripción de un usuario"""
    user_id: Optional[uuid.UUID] = None
    classroom_id: Optional[uuid.UUID] = None


class ReadClassroomUserInput(BaseModel):
    """Para listar inscripciones"""
    id: uuid.UUID = Field(...)
    student_id: uuid.UUID = Field(..., description="ID del usuario (campo del modelo)")
    classroom_id: uuid.UUID = Field(...)
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de última actualización (Unix)")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True
