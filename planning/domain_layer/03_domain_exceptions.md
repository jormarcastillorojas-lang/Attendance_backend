# Domain Exceptions - Excepciones de Dominio

## Definición

Las excepciones de dominio son excepciones específicas que representan errores de negocio en la capa de dominio. Son independientes de la tecnología y se lanzan cuando ocurren situaciones excepcionales.

```python
# domain/exceptions.py

class DomainException(Exception):
    """
    Excepción base para todas las excepciones de dominio
    
    Todas las excepciones específicas del dominio deben heredar de esta clase.
    """
    
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class EntityNotFoundError(DomainException):
    """
    Se lanza cuando no se encuentra una entidad en el repositorio
    
    Usada por Repository.read() y Repository.update()
    """
    
    def __init__(self, entity_type: str, query: str = ""):
        message = f"{entity_type} not found"
        if query:
            message += f": {query}"
        super().__init__(message)


class DuplicateEntityError(DomainException):
    """
    Se lanza cuando se intenta crear una entidad que viola constraints únicos
    
    Usada por Repository.create()
    """
    
    def __init__(self, entity_type: str, field: str, value: str):
        message = f"{entity_type} with {field}='{value}' already exists"
        super().__init__(message)


class ValidationError(DomainException):
    """
    Se lanza cuando una entidad no cumple con las reglas de validación
    
    Usada por Repository.create() y Repository.update()
    """
    
    def __init__(self, message: str):
        super().__init__(message)
```

## Jerarquía de Excepciones

```
Exception (Python built-in)
    └── DomainException (base)
            ├── EntityNotFoundError
            ├── DuplicateEntityError
            └── ValidationError
```

## Excepciones Detalladas

### DomainException

**Propósito**: Clase base para todas las excepciones de dominio

**Características**:
- Almacena el mensaje en `self.message`
- Permite capturar todas las excepciones de dominio con un solo `except`

**Uso**:
```python
try:
    # Operaciones de dominio
    pass
except DomainException as e:
    # Captura cualquier excepción de dominio
    print(f"Error de dominio: {e.message}")
```

---

### EntityNotFoundError

**Propósito**: Indica que no se encontró una entidad en el repositorio

**Cuándo se lanza**:
- `Repository.read()` no encuentra ninguna entidad
- `Repository.update()` no encuentra la entidad a actualizar

**Parámetros**:
- `entity_type`: Nombre de la entidad (ej: "User", "Classroom")
- `query`: Descripción opcional del filtro usado (ej: "id=550e8400...")

**Ejemplos**:
```python
# Ejemplo 1: Sin descripción de query
raise EntityNotFoundError("User")
# Mensaje: "User not found"

# Ejemplo 2: Con descripción de query
raise EntityNotFoundError("User", "id=550e8400-e29b-41d4-a716-446655440000")
# Mensaje: "User not found: id=550e8400-e29b-41d4-a716-446655440000"

# Ejemplo 3: Con email
raise EntityNotFoundError("User", "email=user@example.com")
# Mensaje: "User not found: email=user@example.com"
```

**Uso en Repository**:
```python
async def read(self, query: QueryFilter) -> User:
    result = await self._execute_query(query)
    
    if result is None:
        raise EntityNotFoundError("User", self._describe_query(query))
    
    return result
```

**Manejo en aplicación**:
```python
from fastapi import HTTPException

try:
    user = await user_repository.read(query)
except EntityNotFoundError as e:
    raise HTTPException(status_code=404, detail=e.message)
```

---

### DuplicateEntityError

**Propósito**: Indica que se intenta crear una entidad que viola constraints únicos

**Cuándo se lanza**:
- `Repository.create()` intenta insertar una entidad con valores únicos duplicados
- Ejemplos: email duplicado, documentation_id duplicado, etc.

**Parámetros**:
- `entity_type`: Nombre de la entidad (ej: "User")
- `field`: Campo que viola el constraint (ej: "email")
- `value`: Valor duplicado (ej: "user@example.com")

**Ejemplos**:
```python
# Email duplicado
raise DuplicateEntityError("User", "email", "user@example.com")
# Mensaje: "User with email='user@example.com' already exists"

# Documentation ID duplicado
raise DuplicateEntityError("User", "documentation_id", "12345678")
# Mensaje: "User with documentation_id='12345678' already exists"

# Phone duplicado
raise DuplicateEntityError("User", "phone", "+1234567890")
# Mensaje: "User with phone='+1234567890' already exists"
```

**Uso en Repository**:
```python
from sqlalchemy.exc import IntegrityError

async def create(self, entity: User) -> User:
    try:
        # Intentar insertar
        await self.session.commit()
    except IntegrityError as e:
        # Detectar qué campo causó el error
        if "email" in str(e):
            raise DuplicateEntityError("User", "email", entity.email)
        elif "documentation_id" in str(e):
            raise DuplicateEntityError("User", "documentation_id", entity.documentation_id)
        else:
            raise ValidationError(f"Integrity constraint violation: {str(e)}")
    
    return entity
```

**Manejo en aplicación**:
```python
try:
    user = await user_repository.create(new_user)
except DuplicateEntityError as e:
    raise HTTPException(status_code=409, detail=e.message)
```

---

### ValidationError

**Propósito**: Indica que una entidad no cumple con las reglas de validación

**Cuándo se lanza**:
- `Repository.create()` recibe una entidad inválida
- `Repository.update()` recibe valores inválidos
- Validaciones de base de datos fallan (NOT NULL, CHECK constraints, etc.)

**Parámetros**:
- `message`: Descripción del error de validación

**Ejemplos**:
```python
# Campo requerido faltante
raise ValidationError("Field 'email' is required")

# Valor inválido
raise ValidationError("Field 'age' must be positive")

# Formato inválido
raise ValidationError("Field 'email' has invalid format")

# Constraint de BD
raise ValidationError("Field 'start_date' must be before 'end_date'")
```

**Uso en Repository**:
```python
async def create(self, entity: User) -> User:
    # Validaciones básicas (opcional)
    if not entity.email:
        raise ValidationError("Email is required")
    
    if entity.age < 0:
        raise ValidationError("Age must be positive")
    
    # Intentar crear
    try:
        await self.session.commit()
    except Exception as e:
        raise ValidationError(f"Validation failed: {str(e)}")
    
    return entity
```

**Manejo en aplicación**:
```python
try:
    user = await user_repository.create(new_user)
except ValidationError as e:
    raise HTTPException(status_code=400, detail=e.message)
```

## Mapeo a HTTP Status Codes

En la capa de aplicación (FastAPI), las excepciones de dominio se mapean a códigos HTTP:

| Excepción | HTTP Status | Descripción |
|-----------|-------------|-------------|
| `EntityNotFoundError` | 404 Not Found | Recurso no encontrado |
| `DuplicateEntityError` | 409 Conflict | Conflicto con recurso existente |
| `ValidationError` | 400 Bad Request | Datos inválidos |
| `DomainException` | 500 Internal Server Error | Error genérico |

**Ejemplo de handler global**:
```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from domain.exceptions import EntityNotFoundError, DuplicateEntityError, ValidationError

app = FastAPI()

@app.exception_handler(EntityNotFoundError)
async def entity_not_found_handler(request: Request, exc: EntityNotFoundError):
    return JSONResponse(
        status_code=404,
        content={"error": "Not Found", "message": exc.message}
    )

@app.exception_handler(DuplicateEntityError)
async def duplicate_entity_handler(request: Request, exc: DuplicateEntityError):
    return JSONResponse(
        status_code=409,
        content={"error": "Conflict", "message": exc.message}
    )

@app.exception_handler(ValidationError)
async def validation_error_handler(request: Request, exc: ValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "Bad Request", "message": exc.message}
    )
```

## Patrones de Uso

### Patrón 1: Try-Except en Endpoints

```python
@app.get("/users/{user_id}")
async def get_user(
    user_id: UUID,
    repo: Repository[User] = Depends(get_user_repository)
):
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    try:
        user = await repo.read(query)
        return user.to_dict()
    except EntityNotFoundError as e:
        raise HTTPException(status_code=404, detail=e.message)
```

### Patrón 2: Exception Handlers Globales

```python
# Definir handlers una vez
@app.exception_handler(EntityNotFoundError)
async def handle_not_found(request, exc):
    return JSONResponse(status_code=404, content={"message": exc.message})

# Endpoints más limpios
@app.get("/users/{user_id}")
async def get_user(user_id: UUID, repo: Repository[User] = Depends(get_user_repository)):
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    user = await repo.read(query)  # Lanza excepción si no encuentra
    return user.to_dict()
```

### Patrón 3: Captura Genérica

```python
try:
    # Múltiples operaciones
    user = await user_repo.read(query)
    classroom = await classroom_repo.read(query2)
except DomainException as e:
    # Captura cualquier excepción de dominio
    logger.error(f"Domain error: {e.message}")
    raise HTTPException(status_code=500, detail="Internal server error")
```

## Testing

### Test de Excepciones

```python
import pytest
from domain.exceptions import EntityNotFoundError

@pytest.mark.asyncio
async def test_read_not_found():
    repo = UserSQLAlchemyRepository(session)
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=uuid4())
    
    with pytest.raises(EntityNotFoundError) as exc_info:
        await repo.read(query)
    
    assert "User not found" in str(exc_info.value)
```

### Mock de Excepciones

```python
from unittest.mock import AsyncMock

@pytest.mark.asyncio
async def test_endpoint_handles_not_found():
    mock_repo = AsyncMock(spec=Repository[User])
    mock_repo.read.side_effect = EntityNotFoundError("User")
    
    # Test que el endpoint maneja la excepción correctamente
    with pytest.raises(HTTPException) as exc_info:
        await get_user(user_id=uuid4(), repo=mock_repo)
    
    assert exc_info.value.status_code == 404
```

## Ventajas

✅ **Explícitas**: Errores claros y descriptivos
✅ **Type-safe**: Python puede detectar excepciones no manejadas
✅ **Consistentes**: Mismo formato en toda la aplicación
✅ **Testeables**: Fácil verificar que se lanzan correctamente
✅ **Mapeables**: Fácil convertir a HTTP status codes
✅ **Independientes**: No dependen de tecnología específica

## Consideraciones

### ⚠️ No Abusar de Excepciones
Las excepciones son para casos excepcionales, no para control de flujo normal:

```python
# ❌ Mal uso
try:
    user = await repo.read(query)
except EntityNotFoundError:
    user = None  # Usar None para casos normales

# ✅ Mejor
users = await repo.read_many(query)
user = users[0] if users else None
```

### ⚠️ Mensajes Descriptivos
Incluir información útil en los mensajes:

```python
# ❌ Poco útil
raise EntityNotFoundError("User")

# ✅ Más útil
raise EntityNotFoundError("User", f"id={user_id}")
```

### ⚠️ No Exponer Detalles Internos
En producción, no exponer detalles de la BD al usuario:

```python
# ❌ Expone detalles internos
except IntegrityError as e:
    raise ValidationError(str(e))  # Puede incluir SQL

# ✅ Mensaje genérico
except IntegrityError:
    raise ValidationError("Data integrity violation")
```

## Resumen

- **DomainException**: Clase base para excepciones de dominio
- **EntityNotFoundError**: Entidad no encontrada (404)
- **DuplicateEntityError**: Entidad duplicada (409)
- **ValidationError**: Datos inválidos (400)
- **Uso**: Lanzadas por repositorios, manejadas en aplicación
- **Mapeo**: A HTTP status codes en FastAPI
- **Testing**: Fácil verificar con pytest.raises()
