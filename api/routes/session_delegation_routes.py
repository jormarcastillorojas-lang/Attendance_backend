"""
Session Delegation Routes

Endpoints para gestión de delegaciones de sesión.
"""

from fastapi import APIRouter, Depends
from uuid import UUID

from api.responses import StandardResponse, PaginatedEntity
from api.dependencies import get_session_delegation_service
from services.session_delegation.session_delegation_service import SessionDelegationService
from services.session_delegation.session_delegation_input import CreateSessionDelegationInput, UpdateSessionDelegationInput, ReadSessionDelegationInput
from domain.query.query_filter import QueryFilter

router = APIRouter(prefix="/api/session-delegations", tags=["Session Delegations"])


@router.post("", response_model=StandardResponse[ReadSessionDelegationInput])
async def create_session_delegation(
    input: CreateSessionDelegationInput,
    service: SessionDelegationService = Depends(get_session_delegation_service)
):
    """Crear una nueva delegación de sesión"""
    pass


@router.get("", response_model=StandardResponse[PaginatedEntity[ReadSessionDelegationInput]])
async def list_session_delegations(
    query: QueryFilter = Depends(),
    service: SessionDelegationService = Depends(get_session_delegation_service)
):
    """Listar delegaciones de sesión con filtros y paginación"""
    pass


@router.put("", response_model=StandardResponse[ReadSessionDelegationInput])
async def update_session_delegation(
    id: UUID,
    input: UpdateSessionDelegationInput,
    service: SessionDelegationService = Depends(get_session_delegation_service)
):
    """Actualizar una delegación de sesión existente"""
    pass


@router.delete("", response_model=StandardResponse[dict])
async def delete_session_delegation(
    id: UUID,
    service: SessionDelegationService = Depends(get_session_delegation_service)
):
    """Eliminar una delegación de sesión"""
    pass
