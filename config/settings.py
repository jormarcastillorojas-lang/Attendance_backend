"""
Settings - Configuración de la aplicación

Maneja la configuración usando Pydantic Settings y variables de entorno.
"""

from typing import Optional
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Configuración de la aplicación

    Lee valores desde variables de entorno o archivo .env

    Attributes:
        DATABASE_URL: URL de conexión a PostgreSQL
        DATABASE_ECHO: Si True, imprime queries SQL
        DATABASE_POOL_SIZE: Tamaño del pool de conexiones
        DATABASE_MAX_OVERFLOW: Conexiones adicionales permitidas
        SECRET_KEY: Clave secreta para JWT y encriptación
        ALGORITHM: Algoritmo para JWT (default: HS256)
        ACCESS_TOKEN_EXPIRE_MINUTES: Minutos de expiración del token
        ADMIN_EMAIL: Email del usuario administrador por defecto
        ADMIN_PASSWORD: Contraseña del usuario administrador por defecto
        ADMIN_FIRST_NAME: Nombre del administrador
        ADMIN_LAST_NAME: Apellido del administrador
        ADMIN_DOCUMENTATION_ID: Documento de identidad del administrador
        ADMIN_PHONE: Teléfono del administrador
        ADMIN_ROL_ID: UUID del rol administrador
    """

    # Database
    DATABASE_URL: str
    DATABASE_ECHO: bool = False
    DATABASE_POOL_SIZE: int = 20
    DATABASE_MAX_OVERFLOW: int = 10

    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # Application
    APP_NAME: str = "Attendance Control API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Admin por defecto
    ADMIN_EMAIL: str
    ADMIN_PASSWORD: str
    ADMIN_FIRST_NAME: str
    ADMIN_LAST_NAME: str
    ADMIN_DOCUMENTATION_ID: str
    ADMIN_PHONE: str
    ADMIN_ROL_ID: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """
    Obtiene la instancia singleton de Settings

    Returns:
        Instancia de Settings

    Example:
        settings = get_settings()
        print(settings.DATABASE_URL)
    """
    global _settings

    if _settings is None:
        _settings = Settings()

    return _settings
