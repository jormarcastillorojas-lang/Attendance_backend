"""
Registration Token Routes

Endpoints para gestión de tokens de registro.
"""

from fastapi import APIRouter, Depends
from uuid import UUID

from api.responses import StandardResponse, PaginatedEntity
from api.dependencies import get_registration_token_service
from services.registration_token.registration_token_service import RegistrationTokenService
from services.registration_token.registration_token_input import CreateRegistrationTokenInput, UpdateRegistrationTokenInput, ReadRegistrationTokenInput
from domain.query.query_filter import QueryFilter

router = APIRouter(prefix="/api/registration-tokens", tags=["Registration Tokens"])


@router.post("", response_model=StandardResponse[ReadRegistrationTokenInput])
async def create_registration_token(
    input: CreateRegistrationTokenInput,
    service: RegistrationTokenService = Depends(get_registration_token_service)
):
    """Crear un nuevo token de registro"""
    pass


@router.get("", response_model=StandardResponse[PaginatedEntity[ReadRegistrationTokenInput]])
async def list_registration_tokens(
    query: QueryFilter = Depends(),
    service: RegistrationTokenService = Depends(get_registration_token_service)
):
    """Listar tokens de registro con filtros y paginación"""
    pass


@router.put("", response_model=StandardResponse[ReadRegistrationTokenInput])
async def update_registration_token(
    id: UUID,
    input: UpdateRegistrationTokenInput,
    service: RegistrationTokenService = Depends(get_registration_token_service)
):
    """Actualizar un token de registro existente"""
    pass


@router.delete("", response_model=StandardResponse[dict])
async def delete_registration_token(
    id: UUID,
    service: RegistrationTokenService = Depends(get_registration_token_service)
):
    """Eliminar un token de registro"""
    pass
