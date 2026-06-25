import uuid
from typing import Optional

from pydantic import BaseModel, Field

from models.enums import SessionStatus


class CreateAttendanceSessionInput(BaseModel):
    """Lo que el profesor envía para iniciar una clase"""
    classroom_id: uuid.UUID = Field(..., description="ID de la sección/clase")


class UpdateAttendanceSessionInput(BaseModel):
    """Para cerrar la clase o cancelarla"""
    status: Optional[SessionStatus] = None
    end_time: Optional[int] = Field(None, description="Hora exacta de finalización")
   
        
class ReadAttendanceSessionInput(BaseModel):
    """Para listar sesiones de clase"""
    id: uuid.UUID = Field(...)
    classroom_id: uuid.UUID = Field(...)
    session_date: int = Field(...)
    status: SessionStatus = Field(...)
    start_time: int = Field(...)
    end_time: int = Field(...)
    created_at: int = Field(..., description="Timestamp de creación (Unix)")
    updated_at: int = Field(..., description="Timestamp de actualización (Unix)")
    created_by: uuid.UUID = Field(...)
    updated_by: uuid.UUID = Field(...)

    class Config:
        from_attributes = True        


class CloseSessionInput(BaseModel):
    """Input para cerrar una sesión de asistencia"""
    session_id: uuid.UUID = Field(..., description="ID de la sesión a cerrar")


class CheckInStudentInput(BaseModel):
    """Input para registrar check-in de un estudiante (solo profesor)"""
    session_id: uuid.UUID = Field(..., description="ID de la sesión")
    classroom_user_id: uuid.UUID = Field(..., description="ID de la inscripción del estudiante")


class JustifyAbsenceInput(BaseModel):
    """Input para justificar ausencia de un estudiante (solo profesor)"""
    session_id: uuid.UUID = Field(..., description="ID de la sesión")
    classroom_user_id: uuid.UUID = Field(..., description="ID de la inscripción del estudiante")
