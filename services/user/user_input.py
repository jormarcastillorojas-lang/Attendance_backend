import uuid
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


# --- ENTIDAD: USER (Gestión de cuentas) ---
class CreateUserInput(BaseModel):
    """Lo que el administrador envía para dar de alta a un nuevo usuario"""
    first_name: str = Field(..., min_length=2, max_length=100, description="Nombres del usuario")
    last_name: str = Field(..., min_length=2, max_length=100, description="Apellidos del usuario")
    documentation_id: str = Field(..., min_length=5, max_length=30, description="Cédula, DNI o Pasaporte")
    phone: str = Field(..., min_length=7, max_length=20, description="Número de teléfono de contacto")
    email: EmailStr = Field(..., description="Correo electrónico institucional o personal")
    password: str = Field(..., min_length=8, description="Contraseña de acceso (mínimo 8 caracteres)")
    rol_id: uuid.UUID = Field(..., description="ID del rol asignado (Debe existir en la tabla Rol)")


class UpdateUserInput(BaseModel):
    """Lo que se envía para modificar datos. Casi todo es opcional."""
    first_name: Optional[str] = Field(None, min_length=2, max_length=100)
    last_name: Optional[str] = Field(None, min_length=2, max_length=100)
    phone: Optional[str] = Field(None, min_length=7, max_length=20)
    email: Optional[EmailStr] = Field(None)
    password: Optional[str] = Field(None, min_length=8)
    rol_id: Optional[uuid.UUID] = Field(None)
