import uuid
from typing import Optional

from pydantic import BaseModel, Field


class CreateScheduleInput(BaseModel):
    """Lo que el coordinador envía para definir el horario de una clase"""
    classroom_id: uuid.UUID = Field(..., description="ID de la sección/clase")
    day_of_week: str = Field(..., min_length=5, max_length=15 ,description="Ej: Lunes, Martes, etc.")
    start_time: str = Field(..., description="Hora de inicio, ej: '08:00'")
    end_time: str = Field(..., description="Hora de fin, ej: '10:00'")

    
class UpdateScheduleInput(BaseModel):
    """Para modificar el horario de una clase"""
    day_of_week: Optional[str] = Field(None, min_length=5, max_length=15)
    start_time: Optional[str] = Field(None)
    end_time: Optional[str] = Field(None)
    

class ReadScheduleInput(BaseModel):
    """Para listar horarios"""
    id: uuid.UUID = Field(...)
    classroom_id: uuid.UUID = Field(...)
    day_of_week: str = Field(...)
    start_time: str = Field(...)
    end_time: str = Field(...)
    created_at: int = Field(..., description="Timestamp de creación")
    updated_at: int = Field(..., description="Timestamp de actualización")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True
