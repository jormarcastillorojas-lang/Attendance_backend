import uuid
from typing import Optional

from pydantic import BaseModel, Field

from models.enums import ClassroomStatus


class CreateClassroomInput(BaseModel):
    """Lo que el coordinador envía para crear una nueva sección/clase"""
    teacher_id: uuid.UUID = Field(..., description="ID del perfil del profesor asignado (FK)")
    course_class_id: uuid.UUID = Field(..., description="ID de la materia (FK)")
    start_date: int = Field(..., description="Timestamp de inicio del periodo")
    end_date: int = Field(..., description="Timestamp de fin del periodo")


class UpdateClassroomInput(BaseModel):
    """Para modificar datos de una sección"""
    teacher_id: Optional[uuid.UUID] = None
    status: Optional[ClassroomStatus] = None
    finished: Optional[int] = Field(None, description="Timestamp de cuando se dio por terminada")
    end_date: Optional[int] = None


class ReadClassroomInput(BaseModel):
    """Para listar secciones/clases"""
    id: uuid.UUID = Field(...)
    course_class_id: uuid.UUID = Field(...)
    teacher_id: uuid.UUID = Field(...)
    status: ClassroomStatus = Field(...)
    start_date: int = Field(...)
    end_date: int = Field(...)
    finished: Optional[int] = Field(None)
    created_at: int = Field(..., description="Timestamp de creación")
    updated_at: int = Field(..., description="Timestamp de actualización")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True
