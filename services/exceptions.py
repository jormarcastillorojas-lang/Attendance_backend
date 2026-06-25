"""
Service Exceptions - Excepciones personalizadas para la capa de servicios

Define ServiceError como excepción única para todos los errores de servicios.
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass, field


@dataclass
class ServiceError(Exception):
    """
    Excepción única para todos los errores de servicios
    
    Estructura similar a errores de GraphQL:
    {
        "code": "USER_NOT_FOUND",
        "message": "User not found",
        "extensions": {
            "user_id": "550e8400-e29b-41d4-a716-446655440000"
        }
    }
    
    Características:
    - code: Identificador único del error (para traducción)
    - message: Mensaje estático en inglés (sin interpolación)
    - extensions: Diccionario con data dinámica adicional
    """
    code: str
    message: str
    extensions: Optional[Dict[str, Any]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el error a diccionario para serialización
        
        Returns:
            Diccionario con code, message y extensions
            
        Example:
            {
                "code": "USER_NOT_FOUND",
                "message": "User not found",
                "extensions": {"user_id": "550e8400-..."}
            }
        """
        result = {
            "code": self.code,
            "message": self.message
        }
        if self.extensions:
            result["extensions"] = self.extensions
        return result
    
    def __str__(self) -> str:
        """String representation del error"""
        return f"{self.code}: {self.message}"
