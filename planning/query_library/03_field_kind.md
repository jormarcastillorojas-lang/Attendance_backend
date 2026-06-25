# FieldKind - Tipos de Datos

## FieldKind Enum

Define los tipos de datos soportados para valores en condiciones de filtro.

```python
from enum import Enum

class FieldKind(str, Enum):
    """Tipos de datos para valores de filtro"""
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    UUID = "uuid"
```

## Propósito

`FieldKind` proporciona **type safety** al especificar explícitamente el tipo de dato de cada valor en una condición de filtro. Esto permite:

1. **Validación**: Verificar que el valor sea del tipo correcto
2. **Casting**: Convertir valores al tipo apropiado antes de ejecutar la query
3. **Documentación**: Hacer explícito qué tipo de dato se espera
4. **Compatibilidad**: Facilitar la conversión entre diferentes sistemas de BD

## Uso de Cada Tipo

### STRING
Para campos de texto.

```python
FilterCondition(
    field_name="email",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    value="user@example.com"
)
```

**Casos de uso:**
- Emails
- Nombres
- Descripciones
- Enums almacenados como strings
- Pattern matching (LIKE, ILIKE, REGEX)

### INTEGER
Para números enteros, incluyendo timestamps.

```python
# Comparación numérica
FilterCondition(
    field_name="age",
    operator=Operator.GT,
    kind=FieldKind.INTEGER,
    value=18
)

# Timestamps (fechas como enteros)
FilterCondition(
    field_name="created_at",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[1640995200, 1672531200]
)
```

**Casos de uso:**
- Edades
- Cantidades
- IDs numéricos
- Timestamps (created_at, updated_at)
- Contadores

### FLOAT
Para números decimales.

```python
FilterCondition(
    field_name="price",
    operator=Operator.LTE,
    kind=FieldKind.FLOAT,
    value=99.99
)
```

**Casos de uso:**
- Precios
- Porcentajes
- Medidas con decimales
- Coordenadas geográficas

### BOOLEAN
Para valores booleanos.

```python
FilterCondition(
    field_name="is_active",
    operator=Operator.EQ,
    kind=FieldKind.BOOLEAN,
    value=True
)
```

**Casos de uso:**
- Flags (is_active, is_deleted, is_verified)
- Estados binarios

### UUID
Para identificadores únicos universales.

```python
from uuid import UUID

FilterCondition(
    field_name="id",
    operator=Operator.EQ,
    kind=FieldKind.UUID,
    value="550e8400-e29b-41d4-a716-446655440000"
)

# O con objeto UUID
FilterCondition(
    field_name="user_id",
    operator=Operator.IN,
    kind=FieldKind.UUID,
    values=[
        UUID("550e8400-e29b-41d4-a716-446655440000"),
        UUID("6ba7b810-9dad-11d1-80b4-00c04fd430c8")
    ]
)
```

**Casos de uso:**
- IDs de entidades
- Foreign keys
- Referencias entre tablas

## Casting Automático

El parser de queries debe implementar casting automático basado en `FieldKind`:

```python
def cast_value(value: Any, kind: FieldKind) -> Any:
    """Convierte el valor al tipo correcto según kind"""
    if value is None:
        return None
    
    if kind == FieldKind.STRING:
        return str(value)
    elif kind == FieldKind.INTEGER:
        return int(value)
    elif kind == FieldKind.FLOAT:
        return float(value)
    elif kind == FieldKind.BOOLEAN:
        return bool(value)
    elif kind == FieldKind.UUID:
        from uuid import UUID
        return UUID(value) if isinstance(value, str) else value
    
    return value
```

## Tipos No Incluidos

### ¿Por qué no DATE/DATETIME?
Los timestamps se manejan como `INTEGER`. Esto simplifica el diseño y es compatible con la definición de las entidades DDD donde los campos de fecha son `int`.

```python
# Correcto: usar INTEGER para timestamps
FilterCondition(
    field_name="created_at",
    operator=Operator.GT,
    kind=FieldKind.INTEGER,
    value=1640995200
)
```

### ¿Por qué no ARRAY?
Los arrays se manejan con el operador `IN` y el tipo del elemento:

```python
# Correcto: usar IN con el tipo del elemento
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,  # Tipo del elemento
    values=["admin", "moderator", "user"]
)
```

### ¿Por qué no NULL?
Los valores null se manejan con operadores específicos:

```python
# Correcto: usar IS_NULL
FilterCondition(
    field_name="deleted_at",
    operator=Operator.IS_NULL,
    kind=FieldKind.INTEGER,  # Tipo del campo
    value=None
)
```

## Ejemplos Completos

### Búsqueda de usuarios activos mayores de edad
```python
query = QueryFilter()
query.add_condition("is_active", Operator.EQ, FieldKind.BOOLEAN, value=True)
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
```

### Búsqueda por múltiples IDs
```python
query = QueryFilter()
query.add_condition(
    field_name="id",
    operator=Operator.IN,
    kind=FieldKind.UUID,
    values=[
        "550e8400-e29b-41d4-a716-446655440000",
        "6ba7b810-9dad-11d1-80b4-00c04fd430c8"
    ]
)
```

### Productos en rango de precio
```python
query = QueryFilter()
query.add_condition(
    field_name="price",
    operator=Operator.BETWEEN,
    kind=FieldKind.FLOAT,
    values=[10.00, 100.00]
)
```
