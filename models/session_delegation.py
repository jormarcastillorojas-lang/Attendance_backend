"""
SessionDelegation - Entidad de Delegación de Sesión

Representa la delegación de una sesión de asistencia a otro usuario.
"""

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity
from models.enums import DelegationStatus


@dataclass
class SessionDelegation(Entity):
    """
    Entidad SessionDelegation

    Representa la delegación de una sesión de asistencia a otro usuario.

    Attributes:
        id: Identificador único de la delegación
        auth_token: Token de autenticación para la delegación
        status: Estado de la delegación (pending, used, expired)
        attendance_session_id: ID de la sesión de asistencia
        user_id: ID del usuario al que se delega
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
        created_by: ID del usuario que creó este registro
        updated_by: ID del usuario que actualizó este registro
    """

    id: UUID
    auth_token: str
    status: DelegationStatus
    attendance_session_id: UUID
    user_id: UUID
    created_at: int
    updated_at: int
    created_by: UUID
    updated_by: UUID
