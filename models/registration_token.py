"""
RegistrationToken - Entidad de Token de Registro

Representa un token de registro para nuevos usuarios.
"""

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from domain.entities.entity import Entity
from models.enums import TokenStatus


@dataclass
class RegistrationToken(Entity):
    """
    Entidad RegistrationToken

    Representa un token de registro para que nuevos usuarios se registren.

    Attributes:
        id: Identificador único del token
        token_value: Valor del token (string único)
        id_number: Número de identificación asociado al token
        status: Estado del token (unused, used, expired)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        expires_at: Timestamp de expiración (epoch time)
        user_id: ID del usuario que usó el token (nullable)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    token_value: str
    id_number: str
    status: TokenStatus
    created_at: int
    updated_at: int
    expires_at: int
    user_id: Optional[UUID]
    created_by: UUID
    updated_by: UUID
