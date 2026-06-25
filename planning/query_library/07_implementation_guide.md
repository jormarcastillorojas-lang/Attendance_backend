# Guía de Implementación

## Resumen

Esta guía describe cómo implementar los objetos de parametrización de consultas en el proyecto.

## Archivos a Crear

### 1. domain/query/operators.py

```python
from enum import Enum

class Operator(str, Enum):
    """Operadores de comparación"""
    EQ = "eq"
    NE = "ne"
    GT = "gt"
    GTE = "gte"
    LT = "lt"
    LTE = "lte"
    IN = "in"
    NOT_IN = "not_in"
    LIKE = "like"
    ILIKE = "ilike"
    REGEX = "regex"
    IS_NULL = "is_null"
    IS_NOT_NULL = "is_not_null"
    BETWEEN = "between"

class LogicalOperator(str, Enum):
    """Operadores lógicos"""
    AND = "and"
    OR = "or"
    NOT = "not"
```

### 2. domain/query/field_kind.py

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

### 3. domain/query/query_filter.py

Ver documentación completa en `05_query_filter.md`

### 4. domain/query/__init__.py

```python
from domain.query.operators import Operator, LogicalOperator
from domain.query.field_kind import FieldKind
from domain.query.query_filter import FilterCondition, QueryFilter

__all__ = [
    "Operator",
    "LogicalOperator",
    "FieldKind",
    "FilterCondition",
    "QueryFilter",
]
```

## Próximos Pasos

Una vez implementados los objetos de query, se debe:

1. **Crear la interface de repositorio** (`domain/repositories/i_repository.py`)
   - Definir métodos genéricos que acepten `QueryFilter`
   - `create()`, `read()`, `read_many()`, `update()`, `delete()`, `count()`

2. **Implementar el parser para SQLAlchemy** (`infrastructure/repositories/sqlalchemy/query_parser.py`)
   - Convertir `QueryFilter` → SQLAlchemy WHERE clauses
   - Manejar todos los operadores
   - Aplicar paginación y ordenamiento

3. **Implementar repositorio base con SQLAlchemy** (`infrastructure/repositories/sqlalchemy/base_sqlalchemy_repository.py`)
   - Usar el parser para ejecutar queries
   - Implementar CRUD genérico

4. **Crear modelos SQLAlchemy** (`infrastructure/orm/`)
   - Definir modelos que mapeen a las tablas PostgreSQL

5. **Implementar repositorios específicos** (ej: `UserSQLAlchemyRepository`)
   - Mapeo entre entidades DDD ↔ modelos SQLAlchemy

## Principios de Diseño

### Separación de Responsabilidades

```
┌─────────────────────────────────────────┐
│         Capa de Dominio                 │
│  (Agnóstica de tecnología)              │
│                                         │
│  - QueryFilter                          │
│  - FilterCondition                      │
│  - Operator, LogicalOperator, FieldKind │
│  - IRepository[T]                       │
└─────────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────────┐
│      Capa de Infraestructura            │
│  (Implementaciones específicas)         │
│                                         │
│  - SQLAlchemyQueryParser                │
│  - BaseSQLAlchemyRepository             │
│  - UserSQLAlchemyRepository             │
└─────────────────────────────────────────┘
```

### Flujo de Datos

```
1. Usuario crea QueryFilter
   ↓
2. Pasa QueryFilter al repositorio
   ↓
3. Repositorio usa QueryParser
   ↓
4. QueryParser convierte a SQL
   ↓
5. Se ejecuta la query
   ↓
6. Resultados se mapean a entidades DDD
   ↓
7. Se retornan al usuario
```

### Ventajas de esta Arquitectura

1. **Testeable**: QueryFilter es un objeto simple, fácil de testear
2. **Portable**: Mismo QueryFilter funciona con PostgreSQL, MongoDB, etc.
3. **Type-safe**: FieldKind garantiza tipos correctos
4. **Extensible**: Agregar operadores es trivial
5. **Mantenible**: Lógica de query separada de lógica de negocio
6. **DDD-compliant**: Entidades de dominio no conocen la BD

## Testing

### Unit Tests para QueryFilter

```python
def test_add_condition():
    query = QueryFilter()
    query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
    
    assert len(query.conditions) == 1
    assert query.conditions[0].field == "status"
    assert query.conditions[0].operator == Operator.EQ

def test_pagination():
    query = QueryFilter()
    query.set_pagination(limit=50, offset=100)
    
    assert query.limit == 50
    assert query.offset == 100

def test_logical_operator():
    query = QueryFilter()
    query.set_logical_operator(LogicalOperator.OR)
    
    assert query.logical_operator == LogicalOperator.OR
```

### Integration Tests con Repositorio

```python
@pytest.mark.asyncio
async def test_read_with_filter(user_repository):
    query = QueryFilter()
    query.add_condition("email", Operator.EQ, FieldKind.STRING, value="test@example.com")
    
    user = await user_repository.read(query)
    
    assert user is not None
    assert user.email == "test@example.com"
```

## Consideraciones de Performance

1. **Índices**: Asegurar que los campos filtrados tengan índices en PostgreSQL
2. **Límites**: Implementar límites máximos para `limit` y `offset`
3. **Caching**: Considerar cache para queries frecuentes
4. **N+1 Queries**: Usar eager loading cuando sea necesario

## Seguridad

1. **SQL Injection**: SQLAlchemy maneja esto automáticamente con parámetros
2. **Validación de campos**: Validar que los campos existan en el modelo
3. **Límites de recursos**: Prevenir queries que consuman demasiados recursos
4. **Autorización**: Verificar permisos antes de ejecutar queries

## Documentación

Cada archivo debe incluir:
- Docstrings en clases y métodos
- Type hints completos
- Ejemplos de uso en docstrings
- Referencias a esta documentación de planning
