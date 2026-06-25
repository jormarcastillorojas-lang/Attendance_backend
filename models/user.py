"""
User - Entidad de Usuario

Representa un usuario del sistema (estudiante, profesor, administrador).
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class User(Entity):
    """
    Entidad User

    Representa un usuario del sistema con sus datos personales y credenciales.

    Attributes:
        id: Identificador único del usuario
        first_name: Nombre del usuario
        last_name: Apellido del usuario
        documentation_id: Número de documento de identidad
        phone: Número de teléfono
        email: Correo electrónico (único)
        password: Contraseña hasheada
        rol_id: ID del rol asignado
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    first_name: str
    last_name: str
    documentation_id: str
    phone: str
    email: str
    password: str
    rol_id: UUID
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
