import uuid

from domain.repositories.repository import Repository
from models.session_delegation import SessionDelegation
from services.session_delegation.session_delegation_input import (
    CreateSessionDelegationInput,
    UpdateSessionDelegationInput,
)


class SessionDelegationService:
    def __init__(self, repository: Repository[SessionDelegation]):
        self.repository = repository

    async def delegate_session(self, input_data: CreateSessionDelegationInput) -> SessionDelegation:
        """
        Registra una nueva delegación validando que no haya otra activa
        y que el token sea único.
        """
        pass
    async def get_delegation_by_id(self, delegation_id: uuid.UUID) -> SessionDelegation:
        """Busca la delegación por su ID."""
        pass
    async def validate_token(self, token: str) -> SessionDelegation:
        """
        Valida que un token sea correcto y pertenezca a una delegación pendiente.
        """
        pass
    async def update_delegation_status(self, delegation_id: uuid.UUID, input_data: UpdateSessionDelegationInput) -> SessionDelegation:
        """
        Actualiza el estado de la delegación con reglas de seguridad.   
        """
        pass
    async def revoke_delegation(self, delegation_id: uuid.UUID, user_id: uuid.UUID) -> SessionDelegation:
        """Cancela inmediatamente un permiso de delegación."""
        pass
