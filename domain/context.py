"""
Request Context - Variables de contexto por request

Almacena información del request actual usando contextvars.
"""

from contextvars import ContextVar
from typing import Optional
from uuid import UUID

# Context variable para el ID del usuario actual
# Cada request tiene su propia copia aislada
_current_user_id: ContextVar[Optional[UUID]] = ContextVar(
    'current_user_id', 
    default=None
)


def get_current_user_id() -> Optional[UUID]:
    """
    Obtiene el ID del usuario actual desde el contexto del request
    
    Returns:
        UUID del usuario actual o None si no hay usuario autenticado
        
    Example:
        user_id = get_current_user_id()
        if user_id:
            print(f"Usuario actual: {user_id}")
    """
    return _current_user_id.get()


def set_current_user_id(user_id: UUID) -> None:
    """
    Establece el ID del usuario actual en el contexto del request
    
    Debe ser llamado por el middleware de autenticación.
    
    Args:
        user_id: UUID del usuario autenticado
        
    Example:
        set_current_user_id(user.id)
    """
    _current_user_id.set(user_id)


def clear_current_user_id() -> None:
    """
    Limpia el ID del usuario del contexto
    
    Útil para testing o casos especiales.
    """
    _current_user_id.set(None)
