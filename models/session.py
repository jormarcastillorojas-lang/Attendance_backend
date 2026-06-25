"""
Session - Entidad de Sesión

Representa una sesión activa de usuario en el sistema.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class Session(Entity):
    """
    Entidad Session - Sesión de usuario activa
    
    Attributes:
        id: ID único de la sesión
        user_id: ID del usuario autenticado
        session_token: Token único de sesión (guardado en cookie)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actividad (epoch time)
    """
    id: UUID
    user_id: UUID
    session_token: str
    created_at: int
    updated_at: int
