import uuid
from typing import Optional

from pydantic import BaseModel, Field


# --- ENTIDAD: COURSECLASS (Materias/Cursos) ---
class CreateCourseClassInput(BaseModel):
    """Lo que se envía para registrar una nueva materia"""
    name: str = Field(..., min_length=3, max_length=150, description="Nombre de la materia, ej: Matemáticas I")


class UpdateCourseClassInput(BaseModel):
    """Lo que se envía para modificar una materia. Todo es opcional."""
    name: Optional[str] = Field(None, min_length=3, max_length=150, description= "Nuevo nombre para la materia")
    

class ReadCourseClassInput(BaseModel):
    """Lo que el servidor responde al consultar una materia"""
    id: uuid.UUID = Field(..., description="ID único de la materia")
    name: str = Field(..., description="Nombre de la materia")
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de última actualización (Unix)")

    class Config:
        from_attributes = True        
