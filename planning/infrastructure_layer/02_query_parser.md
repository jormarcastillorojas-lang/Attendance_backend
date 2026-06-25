# Query Parser - Conversión QueryFilter a SQLAlchemy

## Definición

El `SQLAlchemyQueryParser` es el componente que convierte objetos `QueryFilter` genéricos (agnósticos de BD) a queries SQLAlchemy específicas para PostgreSQL.

```python
# infrastructure/repositories/sqlalchemy/query_parser.py

from sqlalchemy import select, and_, or_, not_, func, delete as sql_delete
from sqlalchemy.sql import Select
from domain.query import QueryFilter, FilterCondition, Operator, LogicalOperator, FieldKind

class SQLAlchemyQueryParser:
    """
    Convierte QueryFilter genérico a queries SQLAlchemy
    
    Este parser traduce los objetos de la capa de dominio
    a construcciones específicas de SQLAlchemy.
    """
    
    @staticmethod
    def build_query(table_class, query_filter: QueryFilter) -> Select:
        """
        Construye un SELECT statement de SQLAlchemy desde QueryFilter
        
        Args:
            table_class: Modelo SQLAlchemy (ej: UserTable)
            query_filter: QueryFilter con condiciones, paginación, etc.
            
        Returns:
            SQLAlchemy Select statement
            
        Example:
            stmt = parser.build_query(UserTable, query_filter)
            result = await session.execute(stmt)
            models = result.scalars().all()
        """
        # Iniciar SELECT
        stmt = select(table_class)
        
        # Aplicar filtros (WHERE)
        if query_filter.conditions:
            where_clause = SQLAlchemyQueryParser._build_where_clause(
                table_class, 
                query_filter.conditions,
                query_filter.logical_operator
            )
            stmt = stmt.where(where_clause)
        
        # Aplicar ordenamiento (ORDER BY)
        if query_filter.order_by:
            column = getattr(table_class, query_filter.order_by)
            if query_filter.order_desc:
                stmt = stmt.order_by(column.desc())
            else:
                stmt = stmt.order_by(column.asc())
        
        # Aplicar paginación (LIMIT/OFFSET)
        if query_filter.limit:
            stmt = stmt.limit(query_filter.limit)
        if query_filter.offset:
            stmt = stmt.offset(query_filter.offset)
        
        return stmt
    
    @staticmethod
    def _build_where_clause(table_class, conditions: list[FilterCondition], logical_op: LogicalOperator):
        """
        Construye la cláusula WHERE combinando condiciones
        
        Args:
            table_class: Modelo SQLAlchemy
            conditions: Lista de FilterCondition
            logical_op: Operador lógico (AND, OR, NOT)
            
        Returns:
            SQLAlchemy BinaryExpression
        """
        # Convertir cada condición a expresión SQLAlchemy
        clauses = [
            SQLAlchemyQueryParser._build_condition(table_class, cond)
            for cond in conditions
        ]
        
        # Combinar con operador lógico
        if logical_op == LogicalOperator.AND:
            return and_(*clauses)
        elif logical_op == LogicalOperator.OR:
            return or_(*clauses)
        elif logical_op == LogicalOperator.NOT:
            return not_(and_(*clauses))
    
    @staticmethod
    def _build_condition(table_class, condition: FilterCondition):
        """
        Construye una condición individual
        
        Args:
            table_class: Modelo SQLAlchemy
            condition: FilterCondition con operador y valor(es)
            
        Returns:
            SQLAlchemy BinaryExpression
        """
        # Obtener columna del modelo
        column = getattr(table_class, condition.field)
        value = condition.value
        values = condition.values
        
        # Mapeo de operadores
        if condition.operator == Operator.EQ:
            return column == value
        
        elif condition.operator == Operator.NE:
            return column != value
        
        elif condition.operator == Operator.GT:
            return column > value
        
        elif condition.operator == Operator.GTE:
            return column >= value
        
        elif condition.operator == Operator.LT:
            return column < value
        
        elif condition.operator == Operator.LTE:
            return column <= value
        
        elif condition.operator == Operator.IN:
            return column.in_(values)
        
        elif condition.operator == Operator.NOT_IN:
            return column.notin_(values)
        
        elif condition.operator == Operator.LIKE:
            return column.like(value)
        
        elif condition.operator == Operator.ILIKE:
            return column.ilike(value)
        
        elif condition.operator == Operator.REGEX:
            # PostgreSQL regex operator
            return column.op("~")(value)
        
        elif condition.operator == Operator.IS_NULL:
            return column.is_(None)
        
        elif condition.operator == Operator.IS_NOT_NULL:
            return column.isnot(None)
        
        elif condition.operator == Operator.BETWEEN:
            return column.between(values[0], values[1])
        
        else:
            raise ValueError(f"Unsupported operator: {condition.operator}")
```

## Mapeo de Operadores

| Operator (Domain) | SQLAlchemy | SQL Generado |
|-------------------|------------|--------------|
| `Operator.EQ` | `column == value` | `column = value` |
| `Operator.NE` | `column != value` | `column != value` |
| `Operator.GT` | `column > value` | `column > value` |
| `Operator.GTE` | `column >= value` | `column >= value` |
| `Operator.LT` | `column < value` | `column < value` |
| `Operator.LTE` | `column <= value` | `column <= value` |
| `Operator.IN` | `column.in_(values)` | `column IN (...)` |
| `Operator.NOT_IN` | `column.notin_(values)` | `column NOT IN (...)` |
| `Operator.LIKE` | `column.like(value)` | `column LIKE value` |
| `Operator.ILIKE` | `column.ilike(value)` | `column ILIKE value` |
| `Operator.REGEX` | `column.op("~")(value)` | `column ~ value` |
| `Operator.IS_NULL` | `column.is_(None)` | `column IS NULL` |
| `Operator.IS_NOT_NULL` | `column.isnot(None)` | `column IS NOT NULL` |
| `Operator.BETWEEN` | `column.between(v1, v2)` | `column BETWEEN v1 AND v2` |

## Operadores Lógicos

| LogicalOperator | SQLAlchemy | SQL Generado |
|-----------------|------------|--------------|
| `LogicalOperator.AND` | `and_(*clauses)` | `cond1 AND cond2 AND ...` |
| `LogicalOperator.OR` | `or_(*clauses)` | `cond1 OR cond2 OR ...` |
| `LogicalOperator.NOT` | `not_(and_(*clauses))` | `NOT (cond1 AND cond2 AND ...)` |

## Ejemplos de Conversión

### Ejemplo 1: Búsqueda Simple

```python
# QueryFilter
query = QueryFilter()
query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user@example.com")

# SQL Generado
# SELECT * FROM user WHERE email = 'user@example.com'
```

### Ejemplo 2: Múltiples Condiciones (AND)

```python
# QueryFilter
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)

# SQL Generado
# SELECT * FROM user WHERE status = 'active' AND age >= 18
```

### Ejemplo 3: Múltiples Condiciones (OR)

```python
# QueryFilter
query = QueryFilter()
query.set_logical_operator(LogicalOperator.OR)
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="admin")
query.add_condition("role", Operator.EQ, FieldKind.STRING, value="moderator")

# SQL Generado
# SELECT * FROM user WHERE role = 'admin' OR role = 'moderator'
```

### Ejemplo 4: IN Operator

```python
# QueryFilter
query = QueryFilter()
query.add_condition("id", Operator.IN, FieldKind.UUID, values=[uuid1, uuid2, uuid3])

# SQL Generado
# SELECT * FROM user WHERE id IN ('uuid1', 'uuid2', 'uuid3')
```

### Ejemplo 5: LIKE con Paginación

```python
# QueryFilter
query = QueryFilter()
query.add_condition("email", Operator.LIKE, FieldKind.STRING, value="%@gmail.com")
query.set_pagination(limit=50, offset=0)
query.set_order("created_at", desc=True)

# SQL Generado
# SELECT * FROM user 
# WHERE email LIKE '%@gmail.com' 
# ORDER BY created_at DESC 
# LIMIT 50 OFFSET 0
```

### Ejemplo 6: BETWEEN

```python
# QueryFilter
query = QueryFilter()
query.add_condition("created_at", Operator.BETWEEN, FieldKind.INTEGER, values=[start, end])

# SQL Generado
# SELECT * FROM user WHERE created_at BETWEEN start AND end
```

### Ejemplo 7: IS NULL

```python
# QueryFilter
query = QueryFilter()
query.add_condition("deleted_at", Operator.IS_NULL, FieldKind.INTEGER)

# SQL Generado
# SELECT * FROM user WHERE deleted_at IS NULL
```

## Uso en el Repositorio

```python
# En SQLAlchemyRepository

async def read(self, query: QueryFilter) -> List[T]:
    """Lee entidades usando el parser"""
    
    # Construir query SQLAlchemy
    stmt = self.parser.build_query(self.table_class, query)
    
    # Ejecutar
    result = await self.session.execute(stmt)
    models = result.scalars().all()
    
    # Convertir a entidades
    entities = []
    for model in models:
        model_dict = {c.name: getattr(model, c.name) for c in model.__table__.columns}
        entity = self.entity_class.from_dict(model_dict)
        entities.append(entity)
    
    return entities
```

## Construcción de DELETE

Para el método `delete()`, el parser también puede construir DELETE statements:

```python
@staticmethod
def build_delete(table_class, query_filter: QueryFilter):
    """
    Construye un DELETE statement
    
    Returns:
        SQLAlchemy Delete statement
    """
    stmt = sql_delete(table_class)
    
    if query_filter.conditions:
        where_clause = SQLAlchemyQueryParser._build_where_clause(
            table_class,
            query_filter.conditions,
            query_filter.logical_operator
        )
        stmt = stmt.where(where_clause)
    
    return stmt
```

## Construcción de COUNT

Para el método `count()`:

```python
@staticmethod
def build_count(table_class, query_filter: Optional[QueryFilter] = None):
    """
    Construye un COUNT statement
    
    Returns:
        SQLAlchemy Select statement con COUNT
    """
    stmt = select(func.count()).select_from(table_class)
    
    if query_filter and query_filter.conditions:
        where_clause = SQLAlchemyQueryParser._build_where_clause(
            table_class,
            query_filter.conditions,
            query_filter.logical_operator
        )
        stmt = stmt.where(where_clause)
    
    return stmt
```

## Manejo de Errores

```python
@staticmethod
def _build_condition(table_class, condition: FilterCondition):
    """Construye una condición con validación"""
    
    # Verificar que el campo existe en el modelo
    if not hasattr(table_class, condition.field):
        raise ValueError(f"Field '{condition.field}' not found in {table_class.__name__}")
    
    column = getattr(table_class, condition.field)
    
    # Validar que se proporcionaron los valores necesarios
    if condition.operator in [Operator.IN, Operator.NOT_IN, Operator.BETWEEN]:
        if not condition.values:
            raise ValueError(f"Operator {condition.operator} requires 'values' parameter")
    else:
        if condition.value is None and condition.operator not in [Operator.IS_NULL, Operator.IS_NOT_NULL]:
            raise ValueError(f"Operator {condition.operator} requires 'value' parameter")
    
    # ... resto del código
```

## Optimizaciones

### 1. Eager Loading (si se agregan relaciones)

```python
from sqlalchemy.orm import selectinload

stmt = select(UserTable).options(selectinload(UserTable.rol))
```

### 2. Índices

Asegurar que los campos filtrados frecuentemente tengan índices en PostgreSQL.

### 3. Explain Analyze

Para debugging de performance:

```python
# En desarrollo
stmt = parser.build_query(UserTable, query)
print(stmt.compile(compile_kwargs={"literal_binds": True}))
```

## Ventajas

✅ **Agnóstico**: QueryFilter no conoce SQLAlchemy
✅ **Reutilizable**: Mismo parser para todos los modelos
✅ **Type-safe**: SQLAlchemy valida tipos
✅ **Testeable**: Fácil verificar SQL generado
✅ **Mantenible**: Lógica centralizada

## Consideraciones

### ⚠️ Inyección SQL
SQLAlchemy previene inyección SQL automáticamente usando parámetros:

```python
# Seguro - SQLAlchemy usa parámetros
column == value  # → WHERE column = :value_1
```

### ⚠️ Campos Inexistentes
Validar que los campos existan en el modelo antes de construir la query.

### ⚠️ Performance
Para queries complejas, considerar:
- Índices en campos filtrados
- EXPLAIN ANALYZE para optimizar
- Limitar resultados con paginación

## Resumen

- **Propósito**: Convertir `QueryFilter` → SQLAlchemy queries
- **Métodos**: `build_query()`, `build_delete()`, `build_count()`
- **Operadores**: 14 operadores de comparación soportados
- **Lógica**: AND, OR, NOT
- **Seguro**: Previene inyección SQL
- **Reutilizable**: Un parser para todos los modelos
