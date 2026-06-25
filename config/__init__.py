"""
Config Layer

Capa de configuración que contiene settings y factories.
"""

from config.settings import Settings, get_settings

__all__ = [
    "Settings",
    "get_settings",
]
