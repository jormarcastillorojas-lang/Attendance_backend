# Database Connection - Gestión de Conexiones

## Definición

La gestión de conexiones incluye la configuración del engine async de SQLAlchemy, el session factory, y el dependency injection para FastAPI.

## Engine Async

```python
# infrastructure/database/engine.py

from typing import Optional
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine

# Variable global para el engine
async_engine: Optional[AsyncEngine] = None

def init_engine(database_url: str, echo: bool = False) -> AsyncEngine:
    """
    Inicializa el engine async de SQLAlchemy
    
    Args:
        database_url: URL de conexión (postgresql+asyncpg://...)
        echo: Si True, loguea todas las queries SQL
        
    Returns:
        AsyncEngine configurado
        
    Example:
        from config.settings import settings
        
        engine = init_engine(
            database_url=settings.database_url,
            echo=settings.SQL_ECHO
        )
    """
    global async_engine
    
    async_engine = create_async_engine(
        database_url,
        echo=echo,                  # Log SQL queries
        pool_size=20,               # Número de conexiones en el pool
        max_overflow=10,            # Conexiones adicionales permitidas
        pool_pre_ping=True,         # Verificar conexiones antes de usar
        pool_recycle=3600,          # Reciclar conexiones cada hora
    )
    
    return async_engine

async def dispose_engine():
    """
    Cierra el engine y libera todas las conexiones
    
    Debe llamarse al apagar la aplicación
    """
    global async_engine
    if async_engine:
        await async_engine.dispose()
        async_engine = None

def get_engine() -> AsyncEngine:
    """
    Obtiene el engine global
    
    Raises:
        RuntimeError: Si el engine no ha sido inicializado
    """
    if async_engine is None:
        raise RuntimeError("Engine not initialized. Call init_engine() first.")
    return async_engine
```

## Session Factory

```python
# infrastructure/database/session.py

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker
from infrastructure.database.engine import get_engine

# Variable global para el session factory
AsyncSessionLocal: Optional[async_sessionmaker[AsyncSession]] = None

def init_session_factory():
    """
    Inicializa el session factory
    
    Debe llamarse después de init_engine()
    
    Example:
        init_engine(settings.database_url)
        init_session_factory()
    """
    global AsyncSessionLocal
    
    engine = get_engine()
    
    AsyncSessionLocal = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,     # No expira objetos después de commit
        autoflush=False,             # No hace flush automático
        autocommit=False             # Transacciones explícitas
    )

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency para FastAPI que proporciona una sesión de BD
    
    Crea una nueva sesión por request y la cierra automáticamente
    
    Usage:
        from fastapi import Depends
        
        @app.get("/users")
        async def list_users(session: AsyncSession = Depends(get_db)):
            repo = SQLAlchemyRepository(session, User, UserTable)
            users = await repo.read(query)
            return users
    """
    if AsyncSessionLocal is None:
        raise RuntimeError("Session factory not initialized. Call init_session_factory() first.")
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

def get_session_factory() -> async_sessionmaker[AsyncSession]:
    """
    Obtiene el session factory global
    
    Útil para crear sesiones manualmente fuera de FastAPI
    """
    if AsyncSessionLocal is None:
        raise RuntimeError("Session factory not initialized. Call init_session_factory() first.")
    return AsyncSessionLocal
```

## Inicialización en FastAPI

```python
# main.py

from fastapi import FastAPI
from contextlib import asynccontextmanager
from infrastructure.database.engine import init_engine, dispose_engine
from infrastructure.database.session import init_session_factory
from infrastructure.orm.base import Base
from config.settings import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager para FastAPI
    
    Inicializa conexiones al iniciar y las cierra al apagar
    """
    # Startup
    print("Initializing database connection...")
    
    # Inicializar engine
    init_engine(
        database_url=settings.database_url,
        echo=settings.SQL_ECHO
    )
    
    # Inicializar session factory
    init_session_factory()
    
    # Crear tablas (solo en desarrollo)
    if settings.DEBUG:
        from infrastructure.database.engine import get_engine
        async with get_engine().begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    print("Database connection initialized")
    
    yield
    
    # Shutdown
    print("Closing database connection...")
    await dispose_engine()
    print("Database connection closed")

# Crear app con lifespan
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan
)
```

## Connection Pooling

### Configuración del Pool

```python
create_async_engine(
    database_url,
    pool_size=20,           # Conexiones permanentes en el pool
    max_overflow=10,        # Conexiones adicionales temporales
    pool_pre_ping=True,     # Verificar conexión antes de usar
    pool_recycle=3600,      # Reciclar conexiones cada hora
    pool_timeout=30,        # Timeout para obtener conexión del pool
)
```

### Parámetros del Pool

| Parámetro | Valor Recomendado | Descripción |
|-----------|-------------------|-------------|
| `pool_size` | 20 | Conexiones permanentes en el pool |
| `max_overflow` | 10 | Conexiones adicionales permitidas |
| `pool_pre_ping` | True | Verifica conexión antes de usar |
| `pool_recycle` | 3600 | Recicla conexiones cada hora |
| `pool_timeout` | 30 | Timeout para obtener conexión |

### Cálculo del Pool Size

```
Total conexiones = pool_size + max_overflow
                 = 20 + 10
                 = 30 conexiones máximas
```

**Recomendación**: 
- Para aplicaciones pequeñas: `pool_size=10`, `max_overflow=5`
- Para aplicaciones medianas: `pool_size=20`, `max_overflow=10`
- Para aplicaciones grandes: `pool_size=50`, `max_overflow=20`

## Uso en Endpoints

### Dependency Injection

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.session import get_db

@app.get("/users")
async def list_users(
    session: AsyncSession = Depends(get_db)
):
    """
    Endpoint que usa la sesión de BD
    
    La sesión se crea automáticamente y se cierra al terminar
    """
    repo = SQLAlchemyRepository(session, User, UserTable)
    
    query = QueryFilter()
    users = await repo.read(query)
    
    return [u.to_dict() for u in users]
```

### Múltiples Repositorios

```python
@app.post("/classrooms")
async def create_classroom(
    data: ClassroomCreateRequest,
    session: AsyncSession = Depends(get_db)
):
    """
    Endpoint que usa múltiples repositorios
    
    Todos comparten la misma sesión
    """
    # Crear repositorios
    classroom_repo = SQLAlchemyRepository(session, Classroom, ClassroomTable)
    user_repo = SQLAlchemyRepository(session, User, UserTable)
    
    # Verificar que el teacher existe
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=data.teacher_id)
    teachers = await user_repo.read(query)
    
    if not teachers:
        raise HTTPException(status_code=404, detail="Teacher not found")
    
    # Crear classroom
    new_classroom = Classroom(
        id=uuid4(),
        name=data.name,
        teacher_id=data.teacher_id,
        # ... otros campos
    )
    
    created_classroom = await classroom_repo.create(new_classroom)
    return created_classroom.to_dict()
```

## Transacciones

### Transacción Automática

Por defecto, cada request tiene su propia transacción:

```python
@app.post("/users")
async def create_user(
    data: UserCreateRequest,
    session: AsyncSession = Depends(get_db)
):
    """
    La sesión maneja la transacción automáticamente
    
    Si hay error, hace rollback automático
    """
    repo = SQLAlchemyRepository(session, User, UserTable)
    
    try:
        user = await repo.create(new_user)
        return user.to_dict()
    except DuplicateEntityError as e:
        # El rollback ya se hizo en el repositorio
        raise HTTPException(status_code=409, detail=e.message)
```

### Transacción Explícita (Opcional)

Si necesitas control explícito:

```python
@app.post("/complex-operation")
async def complex_operation(
    session: AsyncSession = Depends(get_db)
):
    """
    Transacción explícita para operaciones complejas
    """
    try:
        # Múltiples operaciones
        user_repo = SQLAlchemyRepository(session, User, UserTable)
        classroom_repo = SQLAlchemyRepository(session, Classroom, ClassroomTable)
        
        user = await user_repo.create(new_user)
        classroom = await classroom_repo.create(new_classroom)
        
        # Commit explícito
        await session.commit()
        
        return {"user_id": str(user.id), "classroom_id": str(classroom.id)}
        
    except Exception as e:
        # Rollback explícito
        await session.rollback()
        raise HTTPException(status_code=500, detail=str(e))
```

## Creación de Tablas

### En Desarrollo (create_all)

```python
# En lifespan o script de inicialización
from infrastructure.orm.base import Base
from infrastructure.database.engine import get_engine

async def create_tables():
    """Crea todas las tablas en la BD"""
    async with get_engine().begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

# Llamar al iniciar la app en desarrollo
if settings.DEBUG:
    await create_tables()
```

### En Producción (Alembic)

```bash
# Inicializar Alembic
alembic init alembic

# Configurar alembic.ini
# sqlalchemy.url = postgresql+asyncpg://user:pass@localhost/db

# Crear migración
alembic revision --autogenerate -m "Initial migration"

# Aplicar migración
alembic upgrade head
```

## Monitoreo y Logging

### Logging de SQL

```python
# En settings
SQL_ECHO = True  # Loguea todas las queries

# En engine
init_engine(database_url, echo=settings.SQL_ECHO)
```

### Logging de Pool

```python
import logging

# Configurar logging
logging.basicConfig()
logging.getLogger('sqlalchemy.pool').setLevel(logging.DEBUG)
```

### Métricas del Pool

```python
from infrastructure.database.engine import get_engine

@app.get("/health/db")
async def db_health():
    """Endpoint de health check con métricas del pool"""
    engine = get_engine()
    pool = engine.pool
    
    return {
        "status": "healthy",
        "pool_size": pool.size(),
        "checked_in": pool.checkedin(),
        "checked_out": pool.checkedout(),
        "overflow": pool.overflow(),
    }
```

## Testing

### Test Database

```python
# conftest.py

import pytest
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from infrastructure.orm.base import Base

@pytest.fixture
async def test_engine():
    """Engine para testing"""
    engine = create_async_engine(
        "postgresql+asyncpg://test:test@localhost/test_db",
        echo=False
    )
    
    # Crear tablas
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Limpiar
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    
    await engine.dispose()

@pytest.fixture
async def async_session(test_engine):
    """Sesión para testing"""
    async_session_maker = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    
    async with async_session_maker() as session:
        yield session
```

## Ventajas

✅ **Connection Pooling**: Reutiliza conexiones eficientemente
✅ **Async**: No bloquea el event loop
✅ **Dependency Injection**: Fácil integración con FastAPI
✅ **Transacciones**: Manejo automático de transacciones
✅ **Lifecycle**: Inicialización y cierre limpios
✅ **Testeable**: Fácil crear sesiones para tests

## Consideraciones

### ⚠️ Pool Size
Ajustar según la carga esperada y recursos disponibles.

### ⚠️ Sesiones
Nunca reusar sesiones entre requests. Cada request debe tener su propia sesión.

### ⚠️ Conexiones
PostgreSQL tiene un límite de conexiones. Asegurar que `pool_size + max_overflow` no exceda el límite.

## Resumen

- **Engine**: `init_engine()` al iniciar la app
- **Session Factory**: `init_session_factory()` después del engine
- **Dependency**: `get_db()` para FastAPI
- **Pool**: 20 conexiones permanentes + 10 overflow
- **Lifespan**: Inicializar en startup, cerrar en shutdown
- **Testing**: Crear engine y sesiones separadas para tests
