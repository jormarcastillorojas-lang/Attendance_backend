"""
Session Manager - Gestión de sesiones de usuario

Maneja la creación, validación y eliminación de sesiones.
"""

import secrets
import time
from typing import Optional
from uuid import UUID, uuid4

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.session import Session


class SessionManager:
    """
    Gestor de sesiones de usuario
    
    Attributes:
        session_repository: Repositorio de sesiones
    """
    
    def __init__(self, session_repository: Repository[Session]):
        self.session_repository = session_repository
    
    async def create_session(self, user_id: UUID) -> Session:
        """
        Crea nueva sesión para usuario
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Sesión creada con token único
        """
        session_token = secrets.token_urlsafe(32)
        current_time = int(time.time())
        
        session = Session(
            id=uuid4(),
            user_id=user_id,
            session_token=session_token,
            created_at=current_time,
            updated_at=current_time
        )
        
        created_session = await self.session_repository.create(session)
        return created_session
    
    async def get_session_by_token(self, session_token: str) -> Optional[Session]:
        """
        Obtiene sesión por token
        
        Args:
            session_token: Token de sesión
            
        Returns:
            Sesión si existe, None si no
        """
        query = QueryFilter()
        query.add_condition("session_token", Operator.EQ, FieldKind.STRING, value=session_token)
        
        sessions = await self.session_repository.read(query)
        return sessions[0] if sessions else None
    
    async def refresh_session(self, session_id: UUID) -> Session:
        """
        Actualiza timestamp de última actividad
        
        Args:
            session_id: ID de la sesión
            
        Returns:
            Sesión actualizada
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        
        sessions = await self.session_repository.read(query)
        if not sessions:
            raise Exception("Sesión no encontrada")
        
        session = sessions[0]
        session.updated_at = int(time.time())
        
        # El método update requiere QueryFilter y entity
        updated_session = await self.session_repository.update(query, session)
        return updated_session
    
    async def delete_session(self, session_id: UUID) -> bool:
        """
        Elimina sesión (logout)
        
        Args:
            session_id: ID de la sesión
            
        Returns:
            True si se eliminó, False si no
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session_id)
        
        deleted = await self.session_repository.delete(query)
        return deleted > 0
