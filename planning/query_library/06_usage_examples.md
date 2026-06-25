# Ejemplos de Uso Completos

## Casos de Uso Comunes

### 1. Búsqueda Simple por ID

```python
from domain.query.query_filter import QueryFilter
from domain.query.operators import Operator
from domain.query.field_kind import FieldKind
from uuid import UUID

# Buscar usuario por ID
user_id = UUID("550e8400-e29b-41d4-a716-446655440000")

query = QueryFilter()
query.add_condition(
    field_name="id",
    operator=Operator.EQ,
    kind=FieldKind.UUID,
    value=user_id
)

user = await user_repository.read(query)
```

### 2. Listar Usuarios Activos con Paginación

```python
# Listar usuarios activos, página 1 (50 registros)
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.set_pagination(limit=50, offset=0)
query.set_order("created_at", desc=True)

users = await user_repository.read_many(query)
```

### 3. Búsqueda por Email

```python
# Buscar usuario por email exacto
query = QueryFilter()
query.add_condition(
    field_name="email",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    value="user@example.com"
)

user = await user_repository.read(query)
```

### 4. Búsqueda por Dominio de Email

```python
# Buscar usuarios con emails de Gmail
query = QueryFilter()
query.add_condition(
    field_name="email",
    operator=Operator.LIKE,
    kind=FieldKind.STRING,
    value="%@gmail.com"
)
query.set_pagination(limit=100)

users = await user_repository.read_many(query)
```

### 5. Filtrar por Múltiples Roles (OR)

```python
# Buscar usuarios que sean admin O moderator
query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="admin")
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="moderator")

users = await user_repository.read_many(query)

# Alternativa más eficiente con IN
query = QueryFilter()
query.add_condition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin", "moderator"]
)

users = await user_repository.read_many(query)
```

### 6. Filtrar por Rango de Edad

```python
# Usuarios entre 18 y 65 años
query = QueryFilter()
query.add_condition(
    field_name="age",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[18, 65]
)

users = await user_repository.read_many(query)
```

### 7. Filtrar por Fecha de Creación

```python
# Usuarios creados en el último mes
import time

one_month_ago = int(time.time()) - (30 * 24 * 60 * 60)
now = int(time.time())

query = QueryFilter()
query.add_condition(
    field_name="created_at",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[one_month_ago, now]
)
query.set_order("created_at", desc=True)

users = await user_repository.read_many(query)
```

### 8. Usuarios No Eliminados

```python
# Usuarios donde deleted_at es NULL
query = QueryFilter()
query.add_condition(
    field_name="deleted_at",
    operator=Operator.IS_NULL,
    kind=FieldKind.INTEGER
)

users = await user_repository.read_many(query)
```

### 9. Búsqueda Compleja con Múltiples Filtros

```python
# Usuarios activos, mayores de 18, con rol admin o moderator
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
query.add_condition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin", "moderator"]
)
query.add_condition("deleted_at", Operator.IS_NULL, kind=FieldKind.INTEGER)
query.set_pagination(limit=100, offset=0)
query.set_order("created_at", desc=True)

users = await user_repository.read_many(query)
```

### 10. Búsqueda con Regex

```python
# Emails que coincidan con patrón específico
query = QueryFilter()
query.add_condition(
    field_name="email",
    operator=Operator.REGEX,
    kind=FieldKind.STRING,
    value=r"^[a-z]+\.[a-z]+@example\.com$",
    regex_options={"case_sensitive": False}
)

users = await user_repository.read_many(query)
```

### 11. Excluir Usuarios Específicos

```python
# Todos los usuarios excepto algunos IDs específicos
excluded_ids = [
    UUID("550e8400-e29b-41d4-a716-446655440000"),
    UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")
]

query = QueryFilter()
query.add_condition(
    field_name="id",
    operator=Operator.NOT_IN,
    kind=FieldKind.UUID,
    values=excluded_ids
)

users = await user_repository.read_many(query)
```

### 12. Contar Registros con Filtro

```python
# Contar usuarios activos
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")

total = await user_repository.count(query)
print(f"Total usuarios activos: {total}")
```

## Integración con FastAPI

### Endpoint de Listado con Filtros Opcionales

```python
from fastapi import FastAPI, Depends, Query
from typing import Optional, List
from uuid import UUID

app = FastAPI()

@app.get("/users")
async def list_users(
    # Filtros
    status: Optional[str] = None,
    role: Optional[str] = None,
    min_age: Optional[int] = None,
    email_pattern: Optional[str] = None,
    
    # Paginación
    limit: int = Query(default=100, le=1000),
    offset: int = Query(default=0, ge=0),
    
    # Ordenamiento
    order_by: str = Query(default="created_at"),
    order_desc: bool = Query(default=True),
    
    # Dependency
    repo: IRepository[User] = Depends(get_user_repository)
):
    """
    Lista usuarios con filtros opcionales
    """
    query = QueryFilter()
    
    # Aplicar filtros si están presentes
    if status:
        query.add_condition("status", Operator.EQ, FieldKind.STRING, value=status)
    
    if role:
        query.add_condition("role", Operator.EQ, FieldKind.STRING, value=role)
    
    if min_age:
        query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=min_age)
    
    if email_pattern:
        query.add_condition("email", Operator.LIKE, FieldKind.STRING, value=f"%{email_pattern}%")
    
    # Configurar paginación y ordenamiento
    query.set_pagination(limit=limit, offset=offset)
    query.set_order(order_by, desc=order_desc)
    
    # Ejecutar query
    users = await repo.read_many(query)
    total = await repo.count(query)
    
    return {
        "data": users,
        "total": total,
        "limit": limit,
        "offset": offset
    }
```

### Endpoint de Búsqueda por ID

```python
@app.get("/users/{user_id}")
async def get_user(
    user_id: UUID,
    repo: IRepository[User] = Depends(get_user_repository)
):
    """
    Obtiene un usuario por ID
    """
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    user = await repo.read(query)
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user
```

### Endpoint de Búsqueda Avanzada

```python
from pydantic import BaseModel

class UserSearchRequest(BaseModel):
    roles: Optional[List[str]] = None
    min_age: Optional[int] = None
    max_age: Optional[int] = None
    email_domain: Optional[str] = None
    created_after: Optional[int] = None
    is_active: Optional[bool] = None

@app.post("/users/search")
async def search_users(
    search: UserSearchRequest,
    limit: int = 100,
    offset: int = 0,
    repo: IRepository[User] = Depends(get_user_repository)
):
    """
    Búsqueda avanzada de usuarios
    """
    query = QueryFilter()
    
    # Filtro por roles (OR)
    if search.roles:
        query.add_condition(
            field_name="role",
            operator=Operator.IN,
            kind=FieldKind.STRING,
            values=search.roles
        )
    
    # Rango de edad
    if search.min_age and search.max_age:
        query.add_condition(
            field_name="age",
            operator=Operator.BETWEEN,
            kind=FieldKind.INTEGER,
            values=[search.min_age, search.max_age]
        )
    elif search.min_age:
        query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=search.min_age)
    elif search.max_age:
        query.add_condition("age", Operator.LTE, FieldKind.INTEGER, value=search.max_age)
    
    # Dominio de email
    if search.email_domain:
        query.add_condition(
            field_name="email",
            operator=Operator.LIKE,
            kind=FieldKind.STRING,
            value=f"%@{search.email_domain}"
        )
    
    # Fecha de creación
    if search.created_after:
        query.add_condition(
            field_name="created_at",
            operator=Operator.GT,
            kind=FieldKind.INTEGER,
            value=search.created_after
        )
    
    # Estado activo
    if search.is_active is not None:
        if search.is_active:
            query.add_condition("deleted_at", Operator.IS_NULL, kind=FieldKind.INTEGER)
        else:
            query.add_condition("deleted_at", Operator.IS_NOT_NULL, kind=FieldKind.INTEGER)
    
    query.set_pagination(limit=limit, offset=offset)
    query.set_order("created_at", desc=True)
    
    users = await repo.read_many(query)
    total = await repo.count(query)
    
    return {
        "data": users,
        "total": total,
        "limit": limit,
        "offset": offset
    }
```

### Endpoint de Actualización

```python
@app.put("/users/{user_id}")
async def update_user(
    user_id: UUID,
    user_data: UserUpdateRequest,
    repo: IRepository[User] = Depends(get_user_repository)
):
    """
    Actualiza un usuario
    """
    # Buscar usuario existente
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    existing_user = await repo.read(query)
    if not existing_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Crear entidad actualizada
    updated_user = User(
        id=existing_user.id,
        first_name=user_data.first_name or existing_user.first_name,
        last_name=user_data.last_name or existing_user.last_name,
        # ... otros campos
        updated_at=int(time.time())
    )
    
    # Actualizar
    result = await repo.update(query, updated_user)
    return result
```

### Endpoint de Eliminación

```python
@app.delete("/users/{user_id}")
async def delete_user(
    user_id: UUID,
    repo: IRepository[User] = Depends(get_user_repository)
):
    """
    Elimina un usuario
    """
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    deleted_count = await repo.delete(query)
    
    if deleted_count == 0:
        raise HTTPException(status_code=404, detail="User not found")
    
    return {"message": "User deleted successfully"}
```

## Casos de Uso Avanzados

### Soft Delete

```python
# Marcar como eliminado (soft delete)
query = QueryFilter()
query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)

user = await repo.read(query)
user.deleted_at = int(time.time())

await repo.update(query, user)
```

### Búsqueda Full-Text Simulada

```python
# Buscar en múltiples campos (simulación de full-text)
search_term = "john"

query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
query.add_condition("first_name", Operator.ILIKE, FieldKind.STRING, value=f"%{search_term}%")
query.add_condition("last_name", Operator.ILIKE, FieldKind.STRING, value=f"%{search_term}%")
query.add_condition("email", Operator.ILIKE, FieldKind.STRING, value=f"%{search_term}%")

users = await repo.read_many(query)
```

### Paginación Infinita

```python
# Cargar más resultados (infinite scroll)
page_size = 50
current_offset = 0

while True:
    query = QueryFilter()
    query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
    query.set_pagination(limit=page_size, offset=current_offset)
    query.set_order("created_at", desc=True)
    
    users = await repo.read_many(query)
    
    if not users:
        break  # No hay más resultados
    
    # Procesar usuarios
    for user in users:
        process_user(user)
    
    current_offset += page_size
```
