import uuid

from domain.repositories.repository import Repository
from models.registration_token import RegistrationToken
from services.registration_token.registration_token_input import CreateRegistrationTokenInput

class RegistrationTokenService:
    def __init__(self, repository: Repository[RegistrationToken]):
        self.repository = repository

    async def create_token(self, input_data: CreateRegistrationTokenInput) -> RegistrationToken:
        """
        Crea una invitación de registro validando que la cédula no tenga una activa.
        """
        pass
    async def validate_token_for_use(self, token_value: str, id_number: str) -> RegistrationToken:
        """
        Verifica si un token es apto para ser usado en un registro.
        """
        pass
    async def mark_as_used(self, token_id: uuid.UUID, user_id: uuid.UUID) -> RegistrationToken:
        """
        Cambia el estado del token a USED y lo vincula al usuario creado.
        """
        pass
    async def revoke_token(self, token_id: uuid.UUID, admin_id: uuid.UUID) -> RegistrationToken:
        """
        Revoca manualmente una invitación.
        """
        pass
    async def get_token_by_id(self, token_id: uuid.UUID) -> RegistrationToken:
        """Busca un registro de token por su ID."""
        pass
