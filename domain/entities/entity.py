"""
Entity - Clase base para todas las entidades de dominio

Proporciona métodos estándar de serialización/deserialización y auditoría.
"""

import time
from abc import ABC
from dataclasses import asdict
from typing import Any, Dict, TypeVar
from uuid import UUID, uuid4
from enum import Enum

T = TypeVar('T', bound='Entity')


class Entity(ABC):
    """
    Clase base abstracta para todas las entidades de dominio

    Proporciona métodos estándar para conversión entre objetos y diccionarios,
    y manejo automático de campos de auditoría.
    """
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte la entidad a diccionario

        Convierte UUIDs a strings y Enums a sus valores para serialización.

        Returns:
            Diccionario con todos los campos de la entidad

        Example:
            user = User(id=uuid4(), email="user@example.com", ...)
            user_dict = user.to_dict()
            # {"id": "550e8400-...", "email": "user@example.com", ...}
        """
        data = asdict(self)
        # Convertir UUIDs a strings y Enums a sus valores
        for key, value in data.items():
            if isinstance(value, UUID):
                data[key] = str(value)
            elif isinstance(value, Enum):
                data[key] = value.value
        return data
    
    @classmethod
    def from_dict(cls: type[T], data: Dict[str, Any]) -> T:
        """
        Crea una entidad desde un diccionario

        Convierte strings a UUIDs cuando sea necesario.

        Args:
            data: Diccionario con los datos de la entidad

        Returns:
            Instancia de la entidad

        Example:
            data = {"id": "550e8400-...", "email": "user@example.com", ...}
            user = User.from_dict(data)
        """
        # Convertir strings a UUIDs si es necesario
        converted_data = {}
        # Obtener anotaciones de tipo de la clase
        annotations = getattr(cls, '__annotations__', {})
        for key, value in data.items():
            # Si el campo está anotado como UUID y el valor es string, convertir
            if key in annotations and annotations[key] == UUID and isinstance(value, str):
                converted_data[key] = UUID(value)
            else:
                converted_data[key] = value
        return cls(**converted_data)
    
    def prepare_for_create(self) -> None:
        """
        Prepara la entidad para ser creada en la base de datos
        
        Setea automáticamente:
        - id: UUID generado
        - created_at: Timestamp actual
        - updated_at: Timestamp actual
        - created_by: ID del usuario actual (si el campo existe)
        - updated_by: ID del usuario actual (si el campo existe)
        
        Este método es llamado automáticamente por el Repository.
        No necesitas llamarlo manualmente desde los servicios.
        
        Example:
            degree = Degree(name="Licenciatura")
            degree.prepare_for_create()
            # degree.id, created_at, updated_at están seteados
        """
        from domain.context import get_current_user_id
        
        # Generar ID si no existe
        if not hasattr(self, 'id') or self.id is None:
            self.id = uuid4()
        
        # Setear timestamps
        current_time = int(time.time())
        self.created_at = current_time
        self.updated_at = current_time
        
        # Setear created_by y updated_by si la entidad los tiene
        if hasattr(self, 'created_by') and hasattr(self, 'updated_by'):
            user_id = get_current_user_id()
            if user_id:
                self.created_by = user_id
                self.updated_by = user_id
    
    def prepare_for_update(self) -> None:
        """
        Prepara la entidad para ser actualizada en la base de datos
        
        Setea automáticamente:
        - updated_at: Timestamp actual
        - updated_by: ID del usuario actual (si el campo existe)
        
        Este método es llamado automáticamente por el Repository.
        No necesitas llamarlo manualmente desde los servicios.
        
        Example:
            degree.name = "Maestría"
            degree.prepare_for_update()
            # degree.updated_at y updated_by están actualizados
        """
        from domain.context import get_current_user_id
        
        # Actualizar timestamp
        self.updated_at = int(time.time())
        
        # Actualizar updated_by si la entidad lo tiene
        if hasattr(self, 'updated_by'):
            user_id = get_current_user_id()
            if user_id:
                self.updated_by = user_id
