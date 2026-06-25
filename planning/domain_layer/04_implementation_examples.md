# Implementation Examples - Ejemplos de Implementación

## Ejemplos Completos de Uso

Esta sección muestra ejemplos prácticos de cómo usar los componentes de la capa de dominio.

## 1. Uso de Entity (from_dict / to_dict)

### Crear entidad desde diccionario

```python
from models.user import User
from uuid import UUID

# Datos que vienen de la base de datos o API
user_data = {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "first_name": "John",
    "last_name": "Doe",
    "documentation_id": "12345678",
    "phone": "+1234567890",
    "email": "john@example.com",
    "password": "hashed_password",
    "rol_id": "6ba7b810-9dad-11d1-80b4-00c04fd430c8",
    "created_by": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "updated_by": "7c9e6679-7425-40de-944b-e07fc1f90ae7",
    "created_at": 1640995200,
    "updated_at": 1640995200
}

# Crear entidad desde diccionario
user = User.from_dict(user_data)

print(user.email)  # john@example.com
print(type(user.id))  # <class 'uuid.UUID'>
```

### Convertir entidad a diccionario

```python
from uuid import uuid4
import time

# Crear entidad manualmente
user = User(
    id=uuid4(),
    first_name="Jane",
    last_name="Smith",
    documentation_id="87654321",
    phone="+0987654321",
    email="jane@example.com",
    password="hashed_password",
    rol_id=uuid4(),
    created_by=uuid4(),
    updated_by=uuid4(),
    created_at=int(time.time()),
    updated_at=int(time.time())
)

# Convertir a diccionario
user_dict = user.to_dict()

print(user_dict["email"])  # jane@example.com
print(type(user_dict["id"]))  # <class 'str'>

# Serializar a JSON
import json
json_str = json.dumps(user_dict)
```

## 2. Uso de Repository

### Crear entidad

```python
from domain.repositories.repository import Repository
from domain.exceptions import DuplicateEntityError, ValidationError
from models.user import User
from uuid import uuid4
import time

async def create_user_example(repo: Repository[User]):
    """Ejemplo de creación de usuario"""
    
    # Crear nueva entidad
    new_user = User(
        id=uuid4(),
        first_name="Alice",
        last_name="Johnson",
        documentation_id="11223344",
        phone="+1122334455",
        email="alice@example.com",
        password="hashed_password",
        rol_id=uuid4(),
        created_by=uuid4(),
        updated_by=uuid4(),
        created_at=int(time.time()),
        updated_at=int(time.time())
    )
    
    try:
        created_user = await repo.create(new_user)
        print(f"Usuario creado: {created_user.id}")
        return created_user
    except DuplicateEntityError as e:
        print(f"Error: {e.message}")
        # Email o documentation_id ya existe
        return None
    except ValidationError as e:
        print(f"Validación fallida: {e.message}")
        return None
```

### Leer entidades

```python
from domain.query import QueryFilter, Operator, FieldKind, LogicalOperator
from domain.exceptions import EntityNotFoundError
from uuid import UUID

async def get_user_by_id(repo: Repository[User], user_id: UUID):
    """Buscar usuario por ID"""
    
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if users:
        user = users[0]
        print(f"Usuario encontrado: {user.email}")
        return user
    else:
        print("Usuario no encontrado")
        return None

async def get_user_by_email(repo: Repository[User], email: str):
    """Buscar usuario por email"""
    
    query = QueryFilter()
    query.add_condition("email", Operator.EQ, FieldKind.STRING, value=email)
    
    users = await repo.read(query)
    return users[0] if users else None

async def list_active_users(repo: Repository[User], limit: int = 50, offset: int = 0):
    """Listar usuarios activos con paginación"""
    
    query = QueryFilter()
    query.add_condition("deleted_at", Operator.IS_NULL, FieldKind.INTEGER)
    query.set_pagination(limit=limit, offset=offset)
    query.set_order("created_at", desc=True)
    
    users = await repo.read(query)
    print(f"Encontrados {len(users)} usuarios activos")
    return users

async def search_users_by_name(repo: Repository[User], name_pattern: str):
    """Buscar usuarios por nombre (LIKE)"""
    
    query = QueryFilter()
    query.set_logical_operator(LogicalOperator.OR)
    query.add_condition("first_name", Operator.ILIKE, FieldKind.STRING, value=f"%{name_pattern}%")
    query.add_condition("last_name", Operator.ILIKE, FieldKind.STRING, value=f"%{name_pattern}%")
    
    users = await repo.read(query)
    return users
```

### Actualizar entidad

```python
async def update_user_email(repo: Repository[User], user_id: UUID, new_email: str):
    """Actualizar email de usuario"""
    
    # Primero, leer el usuario actual
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        print("Usuario no encontrado")
        return None
    
    current_user = users[0]
    
    # Crear entidad actualizada
    updated_user = User(
        id=current_user.id,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        documentation_id=current_user.documentation_id,
        phone=current_user.phone,
        email=new_email,  # Nuevo email
        password=current_user.password,
        rol_id=current_user.rol_id,
        created_by=current_user.created_by,
        updated_by=current_user.updated_by,
        created_at=current_user.created_at,
        updated_at=int(time.time())  # Actualizar timestamp
    )
    
    try:
        # Actualizar en repositorio
        result = await repo.update(query, updated_user)
        print(f"Email actualizado: {result.email}")
        return result
    except EntityNotFoundError as e:
        print(f"Usuario no encontrado: {e.message}")
        return None
    except ValidationError as e:
        print(f"Validación fallida: {e.message}")
        return None
```

### Eliminar entidad

```python
async def delete_user(repo: Repository[User], user_id: UUID):
    """Eliminar usuario por ID"""
    
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    deleted_count = await repo.delete(query)
    
    if deleted_count > 0:
        print(f"Usuario eliminado: {user_id}")
        return True
    else:
        print(f"Usuario no encontrado: {user_id}")
        return False

async def soft_delete_user(repo: Repository[User], user_id: UUID):
    """Soft delete: marcar como eliminado sin borrar"""
    
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        return None
    
    current_user = users[0]
    
    # Crear entidad con deleted_at actualizado
    deleted_user = User(
        id=current_user.id,
        first_name=current_user.first_name,
        last_name=current_user.last_name,
        documentation_id=current_user.documentation_id,
        phone=current_user.phone,
        email=current_user.email,
        password=current_user.password,
        rol_id=current_user.rol_id,
        created_by=current_user.created_by,
        updated_by=current_user.updated_by,
        created_at=current_user.created_at,
        updated_at=int(time.time())
    )
    
    result = await repo.update(query, deleted_user)
    print(f"Usuario marcado como eliminado: {result.id}")
    return result
```

### Contar entidades

```python
async def count_users_by_role(repo: Repository[User], rol_id: UUID):
    """Contar usuarios por rol"""
    
    query = QueryFilter()
    query.add_condition("rol_id", Operator.EQ, FieldKind.UUID, value=rol_id)
    
    count = await repo.count(query)
    print(f"Usuarios con rol {rol_id}: {count}")
    return count

async def count_all_users(repo: Repository[User]):
    """Contar todos los usuarios"""
    
    total = await repo.count()
    print(f"Total de usuarios: {total}")
    return total
```

## 3. Integración con FastAPI

### Endpoints CRUD completos

```python
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from uuid import UUID
from typing import List, Optional

app = FastAPI()

# DTOs (Pydantic schemas)
class UserCreateRequest(BaseModel):
    first_name: str
    last_name: str
    documentation_id: str
    phone: str
    email: str
    password: str
    rol_id: UUID

class UserUpdateRequest(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

class UserResponse(BaseModel):
    id: str
    first_name: str
    last_name: str
    email: str
    created_at: int

# Dependency
def get_user_repository(session = Depends(get_db)) -> Repository[User]:
    return SQLAlchemyRepository(session, User, UserTable)

# CREATE
@app.post("/users", response_model=UserResponse)
async def create_user(
    data: UserCreateRequest,
    repo: Repository[User] = Depends(get_user_repository)
):
    """Crear nuevo usuario"""
    new_user = User(
        id=uuid4(),
        first_name=data.first_name,
        last_name=data.last_name,
        documentation_id=data.documentation_id,
        phone=data.phone,
        email=data.email,
        password=hash_password(data.password),
        rol_id=data.rol_id,
        created_by=uuid4(),  # TODO: obtener del usuario autenticado
        updated_by=uuid4(),
        created_at=int(time.time()),
        updated_at=int(time.time())
    )
    
    try:
        created_user = await repo.create(new_user)
        return UserResponse(**created_user.to_dict())
    except DuplicateEntityError as e:
        raise HTTPException(status_code=409, detail=e.message)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

# READ ONE
@app.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    repo: Repository[User] = Depends(get_user_repository)
):
    """Obtener usuario por ID"""
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserResponse(**users[0].to_dict())

# READ MANY
@app.get("/users", response_model=List[UserResponse])
async def list_users(
    limit: int = 100,
    offset: int = 0,
    email: Optional[str] = None,
    repo: Repository[User] = Depends(get_user_repository)
):
    """Listar usuarios con filtros opcionales"""
    query = QueryFilter()
    
    if email:
        query.add_condition("email", Operator.LIKE, FieldKind.STRING, value=f"%{email}%")
    
    query.set_pagination(limit=limit, offset=offset)
    query.set_order("created_at", desc=True)
    
    users = await repo.read(query)
    return [UserResponse(**u.to_dict()) for u in users]

# UPDATE
@app.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    data: UserUpdateRequest,
    repo: Repository[User] = Depends(get_user_repository)
):
    """Actualizar usuario"""
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    current_user = users[0]
    
    # Actualizar solo campos proporcionados
    updated_user = User(
        id=current_user.id,
        first_name=data.first_name or current_user.first_name,
        last_name=data.last_name or current_user.last_name,
        documentation_id=current_user.documentation_id,
        phone=data.phone or current_user.phone,
        email=data.email or current_user.email,
        password=current_user.password,
        rol_id=current_user.rol_id,
        created_by=current_user.created_by,
        updated_by=uuid4(),  # TODO: obtener del usuario autenticado
        created_at=current_user.created_at,
        updated_at=int(time.time())
    )
    
    try:
        result = await repo.update(query, updated_user)
        return UserResponse(**result.to_dict())
    except EntityNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

# DELETE
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    repo: Repository[User] = Depends(get_user_repository)
):
    """Eliminar usuario"""
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    deleted_count = await repo.delete(query)
    
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}

# COUNT
@app.get("/users/count")
async def count_users(
    repo: Repository[User] = Depends(get_user_repository)
):
    """Contar usuarios"""
    total = await repo.count()
    return {"total": total}
```

## 4. Testing

### Unit Tests

```python
import pytest
from unittest.mock import AsyncMock
from uuid import uuid4

@pytest.mark.asyncio
async def test_create_user():
    """Test crear usuario"""
    mock_repo = AsyncMock(spec=Repository[User])
    
    new_user = User(
        id=uuid4(),
        email="test@example.com",
        # ... otros campos
    )
    
    mock_repo.create.return_value = new_user
    
    result = await mock_repo.create(new_user)
    
    assert result.email == "test@example.com"
    mock_repo.create.assert_called_once_with(new_user)

@pytest.mark.asyncio
async def test_read_user():
    """Test leer usuario"""
    mock_repo = AsyncMock(spec=Repository[User])
    
    expected_user = User(id=uuid4(), email="test@example.com", ...)
    mock_repo.read.return_value = [expected_user]  # Retorna lista
    
    query = QueryFilter()
    users = await mock_repo.read(query)
    
    assert len(users) == 1
    assert users[0].email == "test@example.com"

@pytest.mark.asyncio
async def test_read_user_not_found():
    """Test leer usuario que no existe"""
    mock_repo = AsyncMock(spec=Repository[User])
    mock_repo.read.return_value = []  # Lista vacía
    
    query = QueryFilter()
    users = await mock_repo.read(query)
    
    assert len(users) == 0

@pytest.mark.asyncio
async def test_entity_to_dict():
    """Test conversión de entidad a diccionario"""
    user = User(
        id=uuid4(),
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        # ... otros campos
    )
    
    user_dict = user.to_dict()
    
    assert user_dict["email"] == "john@example.com"
    assert isinstance(user_dict["id"], str)  # UUID convertido a string

@pytest.mark.asyncio
async def test_entity_from_dict():
    """Test creación de entidad desde diccionario"""
    user_data = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "first_name": "Jane",
        "last_name": "Smith",
        "email": "jane@example.com",
        # ... otros campos
    }
    
    user = User.from_dict(user_data)
    
    assert user.email == "jane@example.com"
    assert isinstance(user.id, UUID)  # String convertido a UUID
```

## 5. Helper Functions (Opcional)

Para simplificar el acceso a una sola entidad:

```python
# utils/repository_helpers.py

from typing import Optional, TypeVar
from domain.repositories.repository import Repository
from domain.query import QueryFilter
from domain.exceptions import EntityNotFoundError

T = TypeVar('T')

async def read_one(repo: Repository[T], query: QueryFilter) -> Optional[T]:
    """
    Helper para leer una sola entidad
    
    Returns:
        Entidad si existe, None si no
    """
    results = await repo.read(query)
    return results[0] if results else None

async def read_one_or_raise(repo: Repository[T], query: QueryFilter) -> T:
    """
    Helper para leer una sola entidad o lanzar excepción
    
    Returns:
        Entidad
        
    Raises:
        EntityNotFoundError: Si no existe
    """
    results = await repo.read(query)
    if not results:
        raise EntityNotFoundError(repo.entity_class.__name__)
    return results[0]
```

**Uso de helpers:**

```python
from utils.repository_helpers import read_one, read_one_or_raise

# Con helper que retorna None
user = await read_one(user_repository, query)
if user:
    print(user.email)

# Con helper que lanza excepción
try:
    user = await read_one_or_raise(user_repository, query)
    print(user.email)
except EntityNotFoundError:
    print("No encontrado")
```

## Resumen

Los ejemplos muestran:

✅ **Entity**: Uso de `from_dict()` y `to_dict()`
✅ **Repository**: CRUD completo con QueryFilter
✅ **read()**: SIEMPRE retorna `List[T]` (puede estar vacía)
✅ **Excepciones**: Manejo de errores de dominio
✅ **FastAPI**: Integración en endpoints REST
✅ **Testing**: Unit tests con mocks
✅ **Helpers**: Funciones opcionales para simplificar acceso

Estos patrones se aplican a todas las entidades del sistema.
