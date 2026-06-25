import uuid
from datetime import datetime, time, date
from typing import Optional, List
from pydantic import BaseModel, Field, EmailStr

# --- ENTIDAD: DEGREE (Títulos Académicos / Carreras) ---

class CreateDegreeInput(BaseModel):
    """Lo que el administrador envía para crear un nuevo título (ej: 'Ingeniería de Sistemas')"""
    name: str = Field(..., min_length=3, max_length=150, description="Nombre del título o carrera")


class UpdateDegreeInput(BaseModel):
    """Para corregir o renombrar un título existente"""
    name: Optional[str] = Field(None, min_length=3, max_length=150, description="Nuevo nombre para la carrera o título")

   
class ReadDegreeInput(BaseModel):
    """Lo que la API devuelve al listar los títulos disponibles"""
    id: uuid.UUID = Field(..., description="ID único del título académico")
    name: str = Field(..., description="Nombre del título académico")
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de última actualización (Unix)")

    class Config:
        from_attributes = True    
        
