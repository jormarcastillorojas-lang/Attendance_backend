import uuid
from typing import List

from domain.repositories.repository import Repository
from models.schedule import Schedule
from services.schedule.schedule_input import CreateScheduleInput, UpdateScheduleInput

class ScheduleService:
    def __init__(self, repository: Repository[Schedule]):
        self.repository = repository

    async def create_schedule(self, input_data: CreateScheduleInput) -> Schedule:
        """
        Crea un nuevo horario validando que no choque con otros existentes.
        """
        pass
    async def get_schedule_by_id(self, schedule_id: uuid.UUID) -> Schedule:
        """Obtiene un horario específico por su ID."""
        pass
    async def update_schedule(self, schedule_id: uuid.UUID, input_data: UpdateScheduleInput) -> Schedule:
        """
        Actualiza un horario validando nuevamente los choques si cambian las horas.
        """
        pass
    async def list_schedules_by_classroom(self, classroom_id: uuid.UUID) -> List[Schedule]:
        """
        Retorna los horarios de una sección ordenados lógicamente.
        """
        pass
    async def delete_schedule(self, schedule_id: uuid.UUID) -> bool:
        """Elimina la entrada del horario."""
        pass
