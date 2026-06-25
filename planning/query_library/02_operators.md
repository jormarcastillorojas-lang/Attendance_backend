# Operators - Operadores de Comparación y Lógicos

## Operator Enum

Operadores de comparación para condiciones de filtro.

```python
from enum import Enum

class Operator(str, Enum):
    """Operadores de comparación"""
    EQ = "eq"              # Equal (=)
    NE = "ne"              # Not equal (!=)
    GT = "gt"              # Greater than (>)
    GTE = "gte"            # Greater than or equal (>=)
    LT = "lt"              # Less than (<)
    LTE = "lte"            # Less than or equal (<=)
    IN = "in"              # In list
    NOT_IN = "not_in"      # Not in list
    LIKE = "like"          # Pattern matching
    ILIKE = "ilike"        # Case-insensitive pattern matching
    REGEX = "regex"        # Regular expression
    IS_NULL = "is_null"    # Is null
    IS_NOT_NULL = "is_not_null"  # Is not null
    BETWEEN = "between"    # Between two values
```

## LogicalOperator Enum

Operadores lógicos para combinar múltiples condiciones.

```python
class LogicalOperator(str, Enum):
    """Operadores lógicos para combinar condiciones"""
    AND = "and"  # Todas las condiciones deben cumplirse
    OR = "or"    # Al menos una condición debe cumplirse
    NOT = "not"  # Niega todas las condiciones
```

## Uso de Operadores

### Operadores de Comparación

#### EQ (Equal)
```python
FilterCondition(field_name="status", operator=Operator.EQ, kind=FieldKind.STRING, value="active")
# SQL: WHERE status = 'active'
```

#### GT, GTE, LT, LTE (Comparaciones numéricas)
```python
FilterCondition(field_name="age", operator=Operator.GT, kind=FieldKind.INTEGER, value=18)
# SQL: WHERE age > 18

FilterCondition(field_name="price", operator=Operator.LTE, kind=FieldKind.FLOAT, value=99.99)
# SQL: WHERE price <= 99.99
```

#### IN, NOT_IN (Listas)
```python
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin", "moderator", "user"]
)
# SQL: WHERE role IN ('admin', 'moderator', 'user')
```

#### LIKE, ILIKE (Pattern matching)
```python
FilterCondition(field_name="email", operator=Operator.LIKE, kind=FieldKind.STRING, value="%@gmail.com")
# SQL: WHERE email LIKE '%@gmail.com'

FilterCondition(field_name="name", operator=Operator.ILIKE, kind=FieldKind.STRING, value="%john%")
# SQL: WHERE name ILIKE '%john%'  (case-insensitive)
```

#### REGEX (Regular expressions)
```python
FilterCondition(
    field_name="email",
    operator=Operator.REGEX,
    kind=FieldKind.STRING,
    value=r"^[a-z]+@example\.com$",
    regex_options={"case_sensitive": False}
)
# PostgreSQL: WHERE email ~* '^[a-z]+@example\.com$'
```

#### IS_NULL, IS_NOT_NULL
```python
FilterCondition(field_name="deleted_at", operator=Operator.IS_NULL, kind=FieldKind.INTEGER)
# SQL: WHERE deleted_at IS NULL
```

#### BETWEEN (Rangos)
```python
FilterCondition(
    field_name="created_at",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[1640995200, 1672531200]
)
# SQL: WHERE created_at BETWEEN 1640995200 AND 1672531200
```

### Operadores Lógicos

#### AND (por defecto)
```python
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GT, FieldKind.INTEGER, value=18)
# SQL: WHERE status = 'active' AND age > 18
```

#### OR
```python
query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="admin")
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="moderator")
# SQL: WHERE role = 'admin' OR role = 'moderator'
```

#### NOT
```python
query = QueryFilter()
query.set_logical_operator(LogicalOperator.NOT)
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="deleted")
# SQL: WHERE NOT (status = 'deleted')
```

## Validaciones

### Operadores que requieren `value`
- EQ, NE, GT, GTE, LT, LTE, LIKE, ILIKE, REGEX

### Operadores que requieren `values`
- IN, NOT_IN, BETWEEN

### Operadores que no requieren valor
- IS_NULL, IS_NOT_NULL

### Validaciones especiales
- **BETWEEN**: Requiere exactamente 2 valores en `values`
- **REGEX**: Si no se proporciona `regex_options`, usa defaults:
  ```python
  {
      "case_sensitive": True,
      "multiline": False,
      "dotall": False
  }
  ```
