"""
Schedule Routes

Endpoints para gestión de horarios.
"""

from fastapi import APIRouter, Depends
from uuid import UUID

from api.responses import StandardResponse, PaginatedEntity
from api.dependencies import get_schedule_service
from services.schedule.schedule_service import ScheduleService
from services.schedule.schedule_input import CreateScheduleInput, UpdateScheduleInput, ReadScheduleInput
from domain.query.query_filter import QueryFilter

router = APIRouter(prefix="/api/schedules", tags=["Schedules"])


@router.post("", response_model=StandardResponse[ReadScheduleInput])
async def create_schedule(
    input: CreateScheduleInput,
    service: ScheduleService = Depends(get_schedule_service)
):
    """Crear un nuevo horario"""
    pass


@router.get("", response_model=StandardResponse[PaginatedEntity[ReadScheduleInput]])
async def list_schedules(
    query: QueryFilter = Depends(),
    service: ScheduleService = Depends(get_schedule_service)
):
    """Listar horarios con filtros y paginación"""
    pass


@router.put("", response_model=StandardResponse[ReadScheduleInput])
async def update_schedule(
    id: UUID,
    input: UpdateScheduleInput,
    service: ScheduleService = Depends(get_schedule_service)
):
    """Actualizar un horario existente"""
    pass


@router.delete("", response_model=StandardResponse[dict])
async def delete_schedule(
    id: UUID,
    service: ScheduleService = Depends(get_schedule_service)
):
    """Eliminar un horario"""
    pass
