"""
TeacherProfile - Entidad de Perfil de Profesor

Representa el perfil profesional de un profesor.
"""

from dataclasses import dataclass
from typing import Dict, Any
from uuid import UUID
from domain.entities.entity import Entity


@dataclass
class TeacherProfile(Entity):
    """
    Entidad TeacherProfile

    Representa el perfil profesional de un profesor con su información académica.

    Attributes:
        id: Identificador único del perfil
        user_id: ID del usuario (profesor)
        degree_id: ID del título académico
        specialization: Especializaciones del profesor (JSON)
        created_at: Timestamp de creación (epoch time)
        updated_at: Timestamp de última actualización (epoch time)
    """

    id: UUID
    user_id: UUID
    degree_id: UUID
    specialization: Dict[str, Any]
    created_at: int
    updated_at: int
