# Repository - Clase Base para Repositorios

## Definición

`Repository[T]` es la clase abstracta genérica que define el contrato para acceso a datos. Todas las implementaciones de repositorio deben heredar de esta clase.

```python
# domain/repositories/repository.py

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional
from domain.query.query_filter import QueryFilter
from domain.entities.entity import Entity

T = TypeVar('T', bound=Entity)

class Repository(ABC, Generic[T]):
    """
    Clase abstracta genérica para repositorios
    
    Define el contrato que deben cumplir todas las implementaciones
    de repositorio (PostgreSQL, MongoDB, etc.)
    
    Type parameter:
        T: Tipo de entidad que maneja el repositorio (debe heredar de Entity)
    """
    
    @abstractmethod
    async def create(self, entity: T) -> T:
        """
        Crea una nueva entidad en el repositorio
        
        Args:
            entity: Entidad a crear
            
        Returns:
            Entidad creada (puede incluir campos generados como ID)
            
        Raises:
            DuplicateEntityError: Si ya existe una entidad con valores únicos duplicados
            ValidationError: Si la entidad no cumple con las reglas de validación
            
        Example:
            user = User(id=uuid4(), email="user@example.com", ...)
            created_user = await user_repository.create(user)
        """
        pass
    
    @abstractmethod
    async def read(self, query: QueryFilter) -> List[T]:
        """
        Lee entidades que cumplan con el filtro especificado
        
        SIEMPRE retorna una lista, incluso si se busca una sola entidad.
        La lista estará vacía si no hay coincidencias.
        
        Args:
            query: Filtro de búsqueda (incluye paginación y ordenamiento)
            
        Returns:
            Lista de entidades (puede ser vacía si no hay coincidencias)
            
        Example:
            # Buscar una entidad por ID
            query = QueryFilter()
            query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
            users = await user_repository.read(query)
            user = users[0] if users else None
            
            # Buscar múltiples entidades
            query = QueryFilter()
            query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
            query.set_pagination(limit=50, offset=0)
            query.set_order("created_at", desc=True)
            users = await user_repository.read(query)
        """
        pass
    
    @abstractmethod
    async def update(self, query: QueryFilter, entity: T) -> T:
        """
        Actualiza UNA entidad que cumpla con el filtro especificado
        
        Args:
            query: Filtro para encontrar la entidad a actualizar
            entity: Entidad con los nuevos valores
            
        Returns:
            Entidad actualizada
            
        Raises:
            EntityNotFoundError: Si no se encuentra la entidad
            ValidationError: Si los nuevos valores no son válidos
            
        Example:
            query = QueryFilter()
            query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
            
            updated_user = User(id=user_id, email="newemail@example.com", ...)
            result = await user_repository.update(query, updated_user)
        """
        pass
    
    @abstractmethod
    async def delete(self, query: QueryFilter) -> int:
        """
        Elimina entidades que cumplan con el filtro especificado
        
        Args:
            query: Filtro para encontrar entidades a eliminar
            
        Returns:
            Número de entidades eliminadas
            
        Example:
            query = QueryFilter()
            query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
            deleted_count = await user_repository.delete(query)
            # deleted_count = 1
        """
        pass
    
    @abstractmethod
    async def count(self, query: Optional[QueryFilter] = None) -> int:
        """
        Cuenta entidades que cumplan con el filtro especificado
        
        Args:
            query: Filtro opcional (si es None, cuenta todas las entidades)
            
        Returns:
            Número de entidades que cumplen el filtro
            
        Example:
            # Contar todas
            total = await user_repository.count()
            
            # Contar con filtro
            query = QueryFilter()
            query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
            active_count = await user_repository.count(query)
        """
        pass
```

## Características

### 1. Genérico con Type Parameter
```python
Repository[T]  # T debe heredar de Entity
```

Esto permite:
- Type safety en tiempo de desarrollo
- Autocompletado en IDEs
- Detección de errores de tipo

```python
# Correcto
user_repo: Repository[User] = SQLAlchemyRepository(session, User, UserTable)
users: List[User] = await user_repo.read(query)

# Error de tipo
classrooms: List[Classroom] = await user_repo.read(query)  # Type error!
```

### 2. Métodos Async
Todos los métodos son `async` para soportar operaciones I/O no bloqueantes:
```python
async def create(self, entity: T) -> T:
```

### 3. Usa QueryFilter
Todos los métodos de lectura/actualización/eliminación usan `QueryFilter`:
```python
query = QueryFilter()
query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user@example.com")
users = await repo.read(query)
```

### 4. read() siempre retorna List[T]
El método `read()` SIEMPRE retorna una lista, incluso para búsquedas de una sola entidad:
```python
# Buscar uno
users = await repo.read(query)
user = users[0] if users else None

# Buscar múltiples
users = await repo.read(query)
for user in users:
    print(user.email)
```

## Métodos Detallados

### create()

**Propósito**: Crear una nueva entidad

**Comportamiento**:
- Inserta la entidad en el almacenamiento
- Puede generar valores (ej: ID si no existe)
- Retorna la entidad creada

**Excepciones**:
- `DuplicateEntityError`: Si viola constraints únicos (email, documentation_id, etc.)
- `ValidationError`: Si los datos no son válidos

**Ejemplo**:
```python
from uuid import uuid4
import time

user = User(
    id=uuid4(),
    first_name="John",
    last_name="Doe",
    email="john@example.com",
    # ... otros campos
    created_at=int(time.time()),
    updated_at=int(time.time())
)

try:
    created_user = await user_repository.create(user)
    print(f"Usuario creado: {created_user.id}")
except DuplicateEntityError as e:
    print(f"Error: {e.message}")
```

### read()

**Propósito**: Leer entidades que cumplan con el filtro

**Comportamiento**:
- Busca todas las entidades que cumplan el filtro
- SIEMPRE retorna una lista (puede estar vacía)
- Respeta paginación y ordenamiento del QueryFilter

**Retorno**:
- `List[T]`: Lista de entidades (vacía si no hay coincidencias)

**Ejemplos**:

```python
# Buscar una entidad por ID
query = QueryFilter()
query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)

users = await user_repository.read(query)

if users:
    user = users[0]
    print(f"Usuario encontrado: {user.email}")
else:
    print("Usuario no encontrado")
```

```python
# Buscar múltiples entidades
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.set_pagination(limit=50, offset=0)
query.set_order("created_at", desc=True)

users = await user_repository.read(query)
print(f"Encontrados {len(users)} usuarios activos")
```

```python
# Verificar existencia
query = QueryFilter()
query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user@example.com")

users = await user_repository.read(query)
exists = len(users) > 0
```

### update()

**Propósito**: Actualizar UNA entidad

**Comportamiento**:
- Busca la entidad con el filtro
- Actualiza con los valores de la nueva entidad
- Retorna la entidad actualizada

**Excepciones**:
- `EntityNotFoundError`: Si no encuentra la entidad
- `ValidationError`: Si los nuevos valores no son válidos

**Ejemplo**:
```python
# Buscar por ID
query = QueryFilter()
query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)

# Primero leer el usuario actual
users = await user_repository.read(query)
if not users:
    print("Usuario no encontrado")
    return

current_user = users[0]

# Entidad con nuevos valores
updated_user = User(
    id=user_id,
    email="newemail@example.com",
    # ... otros campos
    updated_at=int(time.time())
)

try:
    result = await user_repository.update(query, updated_user)
    print(f"Usuario actualizado: {result.email}")
except EntityNotFoundError:
    print("Usuario no encontrado")
```

### delete()

**Propósito**: Eliminar entidades

**Comportamiento**:
- Elimina todas las entidades que cumplan el filtro
- Retorna el número de entidades eliminadas
- Retorna 0 si no hay coincidencias (NO lanza excepción)

**Ejemplo**:
```python
# Eliminar por ID
query = QueryFilter()
query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)

deleted_count = await user_repository.delete(query)
if deleted_count > 0:
    print(f"Eliminados {deleted_count} usuarios")
else:
    print("No se encontró el usuario")
```

### count()

**Propósito**: Contar entidades

**Comportamiento**:
- Cuenta entidades que cumplen el filtro
- Si query es None, cuenta todas

**Ejemplo**:
```python
# Contar todas
total = await user_repository.count()
print(f"Total de usuarios: {total}")

# Contar con filtro
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
active_count = await user_repository.count(query)
print(f"Usuarios activos: {active_count}")
```

## Uso en Aplicación

### Dependency Injection (FastAPI)

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from domain.repositories.repository import Repository
from models.user import User

def get_user_repository(
    session: AsyncSession = Depends(get_db)
) -> Repository[User]:
    """Dependency que retorna repositorio de User"""
    return SQLAlchemyRepository(session, User, UserTable)

@app.get("/users/{user_id}")
async def get_user(
    user_id: UUID,
    repo: Repository[User] = Depends(get_user_repository)
):
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return users[0].to_dict()
```

### Testing con Mocks

```python
from unittest.mock import AsyncMock
import pytest

@pytest.mark.asyncio
async def test_get_user():
    # Mock del repositorio
    mock_repo = AsyncMock(spec=Repository[User])
    
    # Configurar comportamiento
    expected_user = User(id=uuid4(), email="test@example.com", ...)
    mock_repo.read.return_value = [expected_user]  # Retorna lista
    
    # Usar en test
    query = QueryFilter()
    users = await mock_repo.read(query)
    
    assert len(users) == 1
    assert users[0].email == "test@example.com"
    mock_repo.read.assert_called_once()
```

## Implementaciones Concretas

Las implementaciones concretas heredan de `Repository[T]`:

```python
# infrastructure/repositories/sqlalchemy/sqlalchemy_repository.py

from sqlalchemy.ext.asyncio import AsyncSession
from domain.repositories.repository import Repository
from models.user import User
from infrastructure.orm.user_model import UserTable

class SQLAlchemyRepository(Repository[T], Generic[T, M]):
    """
    Implementación genérica de Repository usando SQLAlchemy
    
    Funciona para CUALQUIER entidad sin necesidad de subclases
    """
    
    def __init__(
        self, 
        session: AsyncSession,
        entity_class: Type[T],
        table_class: Type[M]
    ):
        self.session = session
        self.entity_class = entity_class
        self.table_class = table_class
    
    async def create(self, entity: T) -> T:
        # Implementación con SQLAlchemy
        pass
    
    async def read(self, query: QueryFilter) -> List[T]:
        # Implementación con SQLAlchemy
        pass
    
    # ... otros métodos
```

## Ventajas

✅ **Type safety**: Genéricos garantizan tipos correctos
✅ **Consistencia**: Todos los repositorios tienen la misma interfaz
✅ **Simple**: Un solo método `read()` para todo
✅ **Testeable**: Fácil crear mocks
✅ **Intercambiable**: Cambiar implementación sin cambiar código cliente
✅ **Pythonic**: `if users:` es natural en Python
✅ **Async**: Soporta alta concurrencia

## Consideraciones

### ⚠️ read() siempre retorna lista
- Siempre verificar `if users:` antes de acceder a `users[0]`
- Para una entidad: `user = users[0] if users else None`
- Para múltiples: `for user in users:`

### ⚠️ delete() retorna int
- No lanza excepción si no encuentra
- Retorna 0 si no hay coincidencias
- Útil para saber cuántos se eliminaron

### ⚠️ update() requiere entidad completa
- No hace updates parciales
- Debe pasar la entidad completa con todos los campos

## Helper Functions (Opcional)

Si quieres simplificar el acceso a una sola entidad:

```python
# utils/repository_helpers.py

async def read_one(repo: Repository[T], query: QueryFilter) -> Optional[T]:
    """Helper para leer una sola entidad"""
    results = await repo.read(query)
    return results[0] if results else None

async def read_one_or_raise(repo: Repository[T], query: QueryFilter) -> T:
    """Helper para leer una sola entidad o lanzar excepción"""
    results = await repo.read(query)
    if not results:
        raise EntityNotFoundError(repo.entity_class.__name__)
    return results[0]
```

## Resumen

- **Clase abstracta**: `Repository[T]` genérica
- **Métodos**: create, read, update, delete, count
- **read()**: SIEMPRE retorna `List[T]` (puede estar vacía)
- **Async**: Todos los métodos son async
- **QueryFilter**: Usado para búsquedas
- **Excepciones**: Lanza excepciones específicas
- **Sin prefijo 'I'**: Clase se llama `Repository`, no `IRepository`
