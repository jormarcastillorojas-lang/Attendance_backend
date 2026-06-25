# QueryFilter - Objeto Principal de Consulta

## Definición

`QueryFilter` es el objeto principal que agrupa todas las condiciones de filtro, configuración de paginación y ordenamiento para una consulta.

```python
from typing import List, Optional
from dataclasses import dataclass, field
from domain.query.operators import Operator, LogicalOperator
from domain.query.field_kind import FieldKind

@dataclass
class QueryFilter:
    """
    Objeto de consulta genérico que parametriza:
    - Filtros (WHERE)
    - Paginación (LIMIT/OFFSET)
    - Ordenamiento (ORDER BY)
    """
    # Filtros
    conditions: List[FilterCondition] = field(default_factory=list)
    logical_operator: LogicalOperator = LogicalOperator.AND
    
    # Paginación
    limit: Optional[int] = None
    offset: Optional[int] = None
    
    # Ordenamiento
    order_by: Optional[str] = None
    order_desc: bool = False
    
    def add_condition(
        self,
        field_name: str,
        operator: Operator,
        kind: FieldKind,
        value: Optional[Any] = None,
        values: Optional[List[Any]] = None,
        regex_options: Optional[dict] = None
    ) -> 'QueryFilter':
        """Agrega una condición y retorna self para encadenar"""
        condition = FilterCondition(
            field=field,
            operator=operator,
            kind=kind,
            value=value,
            values=values,
            regex_options=regex_options
        )
        self.conditions.append(condition)
        return self
    
    def set_logical_operator(self, operator: LogicalOperator) -> 'QueryFilter':
        """Define el operador lógico (AND, OR, NOT)"""
        self.logical_operator = operator
        return self
    
    def set_pagination(self, limit: int, offset: int = 0) -> 'QueryFilter':
        """Configura paginación"""
        self.limit = limit
        self.offset = offset
        return self
    
    def set_order(self, field_name: str, desc: bool = False) -> 'QueryFilter':
        """Configura ordenamiento"""
        self.order_by = field
        self.order_desc = desc
        return self
```

## Atributos

### conditions: List[FilterCondition]
Lista de condiciones de filtro que se aplicarán a la consulta.

**Default:** Lista vacía `[]`

### logical_operator: LogicalOperator
Operador lógico que se usa para combinar todas las condiciones.

**Default:** `LogicalOperator.AND`

**Opciones:**
- `AND`: Todas las condiciones deben cumplirse
- `OR`: Al menos una condición debe cumplirse
- `NOT`: Niega todas las condiciones

### limit: Optional[int]
Número máximo de registros a retornar.

**Default:** `None` (sin límite)

### offset: Optional[int]
Número de registros a saltar antes de comenzar a retornar resultados.

**Default:** `None` (sin offset)

### order_by: Optional[str]
Nombre del campo por el cual ordenar los resultados.

**Default:** `None` (sin ordenamiento)

### order_desc: bool
Si es `True`, ordena de forma descendente. Si es `False`, ordena ascendente.

**Default:** `False` (orden ascendente)

## Métodos

### add_condition()
Agrega una condición de filtro a la lista de condiciones.

**Parámetros:**
- `field`: Nombre del campo
- `operator`: Operador de comparación
- `kind`: Tipo de dato
- `value`: Valor simple (opcional)
- `values`: Valores múltiples (opcional)
- `regex_options`: Opciones de regex (opcional)

**Retorna:** `self` para permitir encadenamiento

**Ejemplo:**
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GT, FieldKind.INTEGER, value=18)
```

### set_logical_operator()
Define el operador lógico para combinar condiciones.

**Parámetros:**
- `operator`: LogicalOperator (AND, OR, NOT)

**Retorna:** `self` para permitir encadenamiento

**Ejemplo:**
```python
query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
```

### set_pagination()
Configura la paginación de resultados.

**Parámetros:**
- `limit`: Número máximo de registros
- `offset`: Número de registros a saltar (default: 0)

**Retorna:** `self` para permitir encadenamiento

**Ejemplo:**
```python
query = QueryFilter()
query.set_pagination(limit=50, offset=100)
```

### set_order()
Configura el ordenamiento de resultados.

**Parámetros:**
- `field`: Nombre del campo por el cual ordenar
- `desc`: Si es True, ordena descendente (default: False)

**Retorna:** `self` para permitir encadenamiento

**Ejemplo:**
```python
query = QueryFilter()
query.set_order("created_at", desc=True)
```

## Ejemplos de Uso

### Ejemplo 1: Filtro simple
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")

# SQL equivalente: WHERE status = 'active'
```

### Ejemplo 2: Múltiples condiciones con AND
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
query.add_condition("role", Operator.IN, FieldKind.STRING, values=["admin", "moderator"])

# SQL equivalente: WHERE status = 'active' AND age >= 18 AND role IN ('admin', 'moderator')
```

### Ejemplo 3: Condiciones con OR
```python
query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user1@example.com")
query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user2@example.com")

# SQL equivalente: WHERE email = 'user1@example.com' OR email = 'user2@example.com'
```

### Ejemplo 4: Filtro con paginación
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.set_pagination(limit=50, offset=0)

# SQL equivalente: WHERE status = 'active' LIMIT 50 OFFSET 0
```

### Ejemplo 5: Filtro con ordenamiento
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.set_order("created_at", desc=True)

# SQL equivalente: WHERE status = 'active' ORDER BY created_at DESC
```

### Ejemplo 6: Consulta completa (filtro + paginación + ordenamiento)
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
query.set_pagination(limit=50, offset=100)
query.set_order("created_at", desc=True)

# SQL equivalente:
# WHERE status = 'active' AND age >= 18
# ORDER BY created_at DESC
# LIMIT 50 OFFSET 100
```

### Ejemplo 7: Búsqueda con LIKE
```python
query = QueryFilter()
query.add_condition("email", Operator.LIKE, FieldKind.STRING, value="%@gmail.com")
query.set_pagination(limit=100)

# SQL equivalente: WHERE email LIKE '%@gmail.com' LIMIT 100
```

### Ejemplo 8: Rango de fechas (BETWEEN)
```python
query = QueryFilter()
query.add_condition(
    field_name="created_at",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[1640995200, 1672531200]
)
query.set_order("created_at", desc=False)

# SQL equivalente:
# WHERE created_at BETWEEN 1640995200 AND 1672531200
# ORDER BY created_at ASC
```

### Ejemplo 9: Búsqueda con regex
```python
query = QueryFilter()
query.add_condition(
    field_name="email",
    operator=Operator.REGEX,
    kind=FieldKind.STRING,
    value=r"^[a-z]+@(gmail|hotmail)\.com$",
    regex_options={"case_sensitive": False}
)

# PostgreSQL equivalente: WHERE email ~* '^[a-z]+@(gmail|hotmail)\.com$'
```

### Ejemplo 10: Filtro con NOT
```python
query = QueryFilter()
query.set_logical_operator(LogicalOperator.NOT)
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="deleted")
query.add_condition("is_banned", Operator.EQ, FieldKind.BOOLEAN, value=True)

# SQL equivalente: WHERE NOT (status = 'deleted' AND is_banned = TRUE)
```

## Encadenamiento de Métodos (Fluent API)

Todos los métodos retornan `self`, permitiendo encadenar llamadas:

```python
query = (QueryFilter()
    .add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
    .add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
    .set_pagination(limit=50, offset=0)
    .set_order("created_at", desc=True))
```

## Uso en Repositorios

```python
# En un endpoint de FastAPI
@app.get("/users")
async def list_users(
    status: str = None,
    min_age: int = None,
    limit: int = 100,
    offset: int = 0,
    repo: IRepository[User] = Depends(get_user_repository)
):
    query = QueryFilter()
    
    if status:
        query.add_condition("status", Operator.EQ, FieldKind.STRING, value=status)
    
    if min_age:
        query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=min_age)
    
    query.set_pagination(limit=limit, offset=offset)
    query.set_order("created_at", desc=True)
    
    users = await repo.read_many(query)
    return users
```

## Conversión a SQL (Ejemplo con PostgreSQL)

El parser de SQLAlchemy convertirá el QueryFilter a queries SQL:

```python
# QueryFilter
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GT, FieldKind.INTEGER, value=18)
query.set_pagination(limit=50, offset=100)
query.set_order("created_at", desc=True)

# SQL generado
"""
SELECT * FROM user
WHERE status = 'active' AND age > 18
ORDER BY created_at DESC
LIMIT 50 OFFSET 100
"""
```

## Validaciones Recomendadas

Aunque no están implementadas en la clase base, se recomienda validar:

1. **Límites de paginación:**
   ```python
   MAX_LIMIT = 1000
   if query.limit and query.limit > MAX_LIMIT:
       raise ValueError(f"Limit cannot exceed {MAX_LIMIT}")
   ```

2. **Campos válidos:**
   ```python
   VALID_FIELDS = ["id", "email", "status", "created_at"]
   if query.order_by and query.order_by not in VALID_FIELDS:
       raise ValueError(f"Invalid field_name: {query.order_by}")
   ```

3. **Offset máximo:**
   ```python
   MAX_OFFSET = 100000
   if query.offset and query.offset > MAX_OFFSET:
       raise ValueError(f"Offset cannot exceed {MAX_OFFSET}")
   ```

Estas validaciones deben implementarse en la capa de aplicación o en el parser específico de cada BD.
