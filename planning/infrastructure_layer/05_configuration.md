# Configuration - Configuración de la Aplicación

## Definición

La configuración de la aplicación se maneja con Pydantic Settings, que permite cargar configuración desde variables de entorno de forma type-safe.

## Settings con Pydantic

```python
# config/settings.py

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """
    Configuración de la aplicación
    
    Lee valores desde variables de entorno o archivo .env
    Proporciona valores por defecto para desarrollo
    """
    
    # ========== Database Configuration ==========
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "attendance_db"
    DB_USER: str = "postgres"
    DB_PASSWORD: str  # Requerido, sin default
    
    # ========== Application Configuration ==========
    APP_NAME: str = "Attendance Control API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # ========== SQLAlchemy Configuration ==========
    SQL_ECHO: bool = False  # Log SQL queries
    POOL_SIZE: int = 20
    MAX_OVERFLOW: int = 10
    POOL_TIMEOUT: int = 30
    POOL_RECYCLE: int = 3600
    
    # ========== API Configuration ==========
    API_PREFIX: str = "/api/v1"
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    
    @property
    def database_url(self) -> str:
        """
        Construye la URL de conexión async para PostgreSQL
        
        Returns:
            URL en formato: postgresql+asyncpg://user:pass@host:port/db
        """
        return (
            f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )
    
    class Config:
        """Configuración de Pydantic Settings"""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

# Instancia global de settings
settings = Settings()
```

## Archivo .env

```env
# .env

# ========== Database Configuration ==========
DB_HOST=localhost
DB_PORT=5432
DB_NAME=attendance_db
DB_USER=postgres
DB_PASSWORD=your_secure_password_here

# ========== Application Configuration ==========
DEBUG=true
APP_NAME=Attendance Control API
APP_VERSION=1.0.0

# ========== SQLAlchemy Configuration ==========
SQL_ECHO=true
POOL_SIZE=20
MAX_OVERFLOW=10

# ========== API Configuration ==========
API_PREFIX=/api/v1
CORS_ORIGINS=["http://localhost:3000","http://localhost:8080"]
```

## Archivo .env.example

```env
# .env.example
# Copiar este archivo a .env y configurar los valores

# ========== Database Configuration ==========
# Host de la base de datos PostgreSQL
DB_HOST=localhost

# Puerto de PostgreSQL (default: 5432)
DB_PORT=5432

# Nombre de la base de datos
DB_NAME=attendance_db

# Usuario de PostgreSQL
DB_USER=postgres

# Contraseña de PostgreSQL (REQUERIDO)
DB_PASSWORD=

# ========== Application Configuration ==========
# Modo debug (true para desarrollo, false para producción)
DEBUG=false

# Nombre de la aplicación
APP_NAME=Attendance Control API

# Versión de la API
APP_VERSION=1.0.0

# ========== SQLAlchemy Configuration ==========
# Mostrar queries SQL en logs (true para desarrollo)
SQL_ECHO=false

# Tamaño del pool de conexiones
POOL_SIZE=20

# Conexiones adicionales permitidas
MAX_OVERFLOW=10

# ========== API Configuration ==========
# Prefijo para todas las rutas de la API
API_PREFIX=/api/v1

# Orígenes permitidos para CORS (JSON array)
CORS_ORIGINS=["http://localhost:3000"]
```

## Uso de Settings

### En la Aplicación

```python
# main.py

from fastapi import FastAPI
from config.settings import settings

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# Configurar CORS
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### En Database Connection

```python
# Al inicializar el engine

from config.settings import settings
from infrastructure.database.engine import init_engine

init_engine(
    database_url=settings.database_url,
    echo=settings.SQL_ECHO
)
```

### En Endpoints

```python
from config.settings import settings

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "debug": settings.DEBUG
    }
```

## Configuración por Entorno

### Desarrollo

```env
# .env.development

DEBUG=true
SQL_ECHO=true
DB_HOST=localhost
DB_NAME=attendance_db_dev
```

### Testing

```env
# .env.test

DEBUG=true
SQL_ECHO=false
DB_HOST=localhost
DB_NAME=attendance_db_test
```

### Producción

```env
# .env.production

DEBUG=false
SQL_ECHO=false
DB_HOST=production-db-host.example.com
DB_NAME=attendance_db
POOL_SIZE=50
MAX_OVERFLOW=20
```

### Cargar Configuración Específica

```python
import os
from config.settings import Settings

# Determinar entorno
env = os.getenv("ENVIRONMENT", "development")

# Cargar settings del entorno específico
settings = Settings(_env_file=f".env.{env}")
```

## Variables de Entorno del Sistema

También puedes usar variables de entorno del sistema sin archivo .env:

```bash
# Linux/Mac
export DB_PASSWORD="my_password"
export DEBUG="true"
python main.py

# Windows
set DB_PASSWORD=my_password
set DEBUG=true
python main.py

# Docker
docker run -e DB_PASSWORD=my_password -e DEBUG=true myapp
```

## Validación de Configuración

Pydantic valida automáticamente los tipos:

```python
class Settings(BaseSettings):
    DB_PORT: int = 5432  # Debe ser int
    DEBUG: bool = False  # Debe ser bool
    POOL_SIZE: int = 20  # Debe ser int

# Si .env tiene DB_PORT=abc, lanzará error de validación
```

### Validación Custom

```python
from pydantic import field_validator

class Settings(BaseSettings):
    DB_PASSWORD: str
    POOL_SIZE: int = 20
    
    @field_validator('DB_PASSWORD')
    @classmethod
    def validate_password(cls, v):
        """Valida que la contraseña no esté vacía"""
        if not v or len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        return v
    
    @field_validator('POOL_SIZE')
    @classmethod
    def validate_pool_size(cls, v):
        """Valida que el pool size sea razonable"""
        if v < 1 or v > 100:
            raise ValueError('Pool size must be between 1 and 100')
        return v
```

## Secrets y Seguridad

### NO Commitear .env

```gitignore
# .gitignore

# Environment files
.env
.env.*
!.env.example

# Python
__pycache__/
*.py[cod]
*$py.class
```

### Usar Secrets en Producción

```python
# Para producción, usar servicios de secrets management

# AWS Secrets Manager
# Azure Key Vault
# Google Secret Manager
# HashiCorp Vault

# Ejemplo con AWS Secrets Manager
import boto3
import json

def get_secret():
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId='attendance-db-password')
    return json.loads(response['SecretString'])

# Sobrescribir settings
secrets = get_secret()
settings.DB_PASSWORD = secrets['password']
```

## Configuración Avanzada

### Múltiples Fuentes

```python
class Settings(BaseSettings):
    """Settings que lee de múltiples fuentes"""
    
    class Config:
        # Orden de prioridad (mayor a menor):
        # 1. Variables de entorno del sistema
        # 2. Archivo .env
        # 3. Valores por defecto
        
        env_file = ".env"
        env_file_encoding = "utf-8"
        
        # Permitir valores extra (no definidos en la clase)
        extra = "allow"
```

### Settings Anidados

```python
from pydantic import BaseModel

class DatabaseSettings(BaseModel):
    host: str = "localhost"
    port: int = 5432
    name: str = "attendance_db"
    user: str = "postgres"
    password: str

class Settings(BaseSettings):
    database: DatabaseSettings
    debug: bool = False
    
    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.database.user}:{self.database.password}"
            f"@{self.database.host}:{self.database.port}/{self.database.name}"
        )

# En .env usar prefijo
# DATABASE__HOST=localhost
# DATABASE__PORT=5432
```

## Testing

### Override Settings en Tests

```python
# conftest.py

import pytest
from config.settings import Settings

@pytest.fixture
def test_settings():
    """Settings para testing"""
    return Settings(
        DB_HOST="localhost",
        DB_NAME="test_db",
        DB_USER="test",
        DB_PASSWORD="test",
        DEBUG=True,
        SQL_ECHO=False
    )

@pytest.fixture
def override_settings(test_settings):
    """Override settings globales"""
    from config import settings as global_settings
    
    # Guardar settings originales
    original = global_settings.settings
    
    # Usar settings de test
    global_settings.settings = test_settings
    
    yield test_settings
    
    # Restaurar settings originales
    global_settings.settings = original
```

## Logging de Configuración

```python
# Al iniciar la app

import logging

logger = logging.getLogger(__name__)

def log_settings():
    """Loguea configuración (sin passwords)"""
    logger.info(f"App Name: {settings.APP_NAME}")
    logger.info(f"Version: {settings.APP_VERSION}")
    logger.info(f"Debug: {settings.DEBUG}")
    logger.info(f"DB Host: {settings.DB_HOST}")
    logger.info(f"DB Name: {settings.DB_NAME}")
    logger.info(f"Pool Size: {settings.POOL_SIZE}")
    # NO loguear DB_PASSWORD

# En startup
log_settings()
```

## Ventajas

✅ **Type-safe**: Pydantic valida tipos automáticamente
✅ **Centralizado**: Toda la configuración en un solo lugar
✅ **Flexible**: Soporta múltiples fuentes (.env, variables de entorno)
✅ **Validación**: Validación automática y custom
✅ **Documentado**: Type hints documentan la configuración
✅ **Testeable**: Fácil override en tests

## Consideraciones

### ⚠️ Passwords
NUNCA commitear passwords en el repositorio. Usar .env y agregarlo a .gitignore.

### ⚠️ Valores por Defecto
Solo usar defaults para desarrollo. En producción, todas las variables críticas deben estar explícitas.

### ⚠️ Validación
Validar valores críticos (passwords no vacíos, rangos válidos, etc.)

## Resumen

- **Settings**: Clase con Pydantic Settings
- **Archivo .env**: Variables de entorno
- **Type-safe**: Validación automática de tipos
- **Property**: `database_url` construye URL de conexión
- **Global**: Instancia `settings` importable
- **Seguridad**: NO commitear .env, usar .env.example
- **Testing**: Override settings en tests
