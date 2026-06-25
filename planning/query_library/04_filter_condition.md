# FilterCondition - Condición de Filtro Individual

## Definición

`FilterCondition` representa una condición de filtro individual que se puede aplicar a un campo específico.

```python
from typing import Any, List, Optional
from dataclasses import dataclass
from domain.query.operators import Operator
from domain.query.field_kind import FieldKind

@dataclass
class FilterCondition:
    """
    Representa una condición de filtro individual
    """
    field_name: str                          # Nombre del campo a filtrar
    operator: Operator                  # Operador de comparación
    kind: FieldKind                     # Tipo de dato del valor
    value: Optional[Any] = None         # Valor simple (para EQ, GT, LIKE, etc.)
    values: Optional[List[Any]] = None  # Valores múltiples (para IN, BETWEEN)
    regex_options: Optional[dict] = None # Opciones para operador REGEX
    
    def __post_init__(self):
        """Validaciones básicas"""
        # Operadores que requieren values en vez de value
        multi_value_operators = [Operator.IN, Operator.NOT_IN, Operator.BETWEEN]
        
        if self.operator in multi_value_operators:
            if self.values is None or len(self.values) == 0:
                raise ValueError(f"Operator {self.operator} requires 'values' to be set")
            if self.operator == Operator.BETWEEN and len(self.values) != 2:
                raise ValueError(f"Operator BETWEEN requires exactly 2 values")
        
        # Operadores que requieren value
        single_value_operators = [
            Operator.EQ, Operator.NE, Operator.GT, Operator.GTE,
            Operator.LT, Operator.LTE, Operator.LIKE, Operator.ILIKE, Operator.REGEX
        ]
        
        if self.operator in single_value_operators and self.value is None:
            raise ValueError(f"Operator {self.operator} requires 'value' to be set")
        
        # REGEX requiere regex_options
        if self.operator == Operator.REGEX and self.regex_options is None:
            # Default regex options
            self.regex_options = {
                "case_sensitive": True,
                "multiline": False,
                "dotall": False
            }
```

## Atributos

### field_name: str
Nombre del campo de la entidad sobre el cual se aplicará la condición.

**Ejemplos:**
- `"email"`
- `"age"`
- `"created_at"`
- `"status"`

### operator: Operator
Operador de comparación a utilizar (ver `operators.md`).

### kind: FieldKind
Tipo de dato del valor (ver `field_kind.md`).

### value: Optional[Any]
Valor simple para operadores que comparan con un solo valor.

**Usado por:**
- EQ, NE, GT, GTE, LT, LTE
- LIKE, ILIKE
- REGEX

**Ejemplo:**
```python
value="active"
value=18
value=99.99
```

### values: Optional[List[Any]]
Lista de valores para operadores que requieren múltiples valores.

**Usado por:**
- IN, NOT_IN (lista de valores)
- BETWEEN (exactamente 2 valores)

**Ejemplo:**
```python
values=["admin", "moderator", "user"]
values=[1640995200, 1672531200]
```

### regex_options: Optional[dict]
Opciones de configuración para el operador REGEX.

**Estructura:**
```python
{
    "case_sensitive": bool,  # True = sensible a mayúsculas/minúsculas
    "multiline": bool,       # True = ^ y $ coinciden con inicio/fin de línea
    "dotall": bool          # True = . coincide con saltos de línea
}
```

**Defaults:**
```python
{
    "case_sensitive": True,
    "multiline": False,
    "dotall": False
}
```

## Validaciones en __post_init__

### 1. Validación de values para operadores múltiples
```python
# ❌ Error: IN sin values
FilterCondition(field_name="role", operator=Operator.IN, kind=FieldKind.STRING)

# ✅ Correcto
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin", "user"]
)
```

### 2. Validación de BETWEEN
```python
# ❌ Error: BETWEEN con 1 valor
FilterCondition(
    field_name="age",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[18]
)

# ❌ Error: BETWEEN con 3 valores
FilterCondition(
    field_name="age",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[18, 30, 40]
)

# ✅ Correcto: exactamente 2 valores
FilterCondition(
    field_name="age",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[18, 65]
)
```

### 3. Validación de value para operadores simples
```python
# ❌ Error: EQ sin value
FilterCondition(field_name="status", operator=Operator.EQ, kind=FieldKind.STRING)

# ✅ Correcto
FilterCondition(
    field_name="status",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    value="active"
)
```

### 4. Defaults para regex_options
```python
# Sin regex_options - se asignan defaults automáticamente
condition = FilterCondition(
    field_name="email",
    operator=Operator.REGEX,
    kind=FieldKind.STRING,
    value=r"^[a-z]+@example\.com$"
)
# condition.regex_options = {"case_sensitive": True, "multiline": False, "dotall": False}
```

## Ejemplos de Uso

### Condición simple de igualdad
```python
FilterCondition(
    field_name="status",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    value="active"
)
```

### Comparación numérica
```python
FilterCondition(
    field_name="age",
    operator=Operator.GTE,
    kind=FieldKind.INTEGER,
    value=18
)
```

### Lista de valores (IN)
```python
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin", "moderator", "user"]
)
```

### Rango de valores (BETWEEN)
```python
FilterCondition(
    field_name="created_at",
    operator=Operator.BETWEEN,
    kind=FieldKind.INTEGER,
    values=[1640995200, 1672531200]
)
```

### Pattern matching
```python
FilterCondition(
    field_name="email",
    operator=Operator.LIKE,
    kind=FieldKind.STRING,
    value="%@gmail.com"
)
```

### Regular expression
```python
FilterCondition(
    field_name="phone",
    operator=Operator.REGEX,
    kind=FieldKind.STRING,
    value=r"^\+1\d{10}$",
    regex_options={"case_sensitive": False}
)
```

### Verificación de NULL
```python
FilterCondition(
    field_name="deleted_at",
    operator=Operator.IS_NULL,
    kind=FieldKind.INTEGER
)
```

### UUID
```python
FilterCondition(
    field_name="id",
    operator=Operator.EQ,
    kind=FieldKind.UUID,
    value="550e8400-e29b-41d4-a716-446655440000"
)
```

## Casos de Error Comunes

### Error 1: Usar value con IN
```python
# ❌ Incorrecto
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    value="admin"  # Debería ser values
)

# ✅ Correcto
FilterCondition(
    field_name="role",
    operator=Operator.IN,
    kind=FieldKind.STRING,
    values=["admin"]
)
```

### Error 2: Usar values con EQ
```python
# ❌ Incorrecto
FilterCondition(
    field_name="status",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    values=["active"]  # Debería ser value
)

# ✅ Correcto
FilterCondition(
    field_name="status",
    operator=Operator.EQ,
    kind=FieldKind.STRING,
    value="active"
)
```

### Error 3: BETWEEN con valores incorrectos
```python
# ❌ Incorrecto: solo 1 valor
FilterCondition(
    field_name="price",
    operator=Operator.BETWEEN,
    kind=FieldKind.FLOAT,
    values=[10.00]
)

# ✅ Correcto: 2 valores
FilterCondition(
    field_name="price",
    operator=Operator.BETWEEN,
    kind=FieldKind.FLOAT,
    values=[10.00, 100.00]
)
```
