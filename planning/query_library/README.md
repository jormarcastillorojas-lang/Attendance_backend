# Planning - Arquitectura de Query Objects

Esta carpeta contiene la documentación completa del diseño de objetos de parametrización de consultas para el proyecto de backend de asistencia.

## Índice de Documentos

1. **[01_query_objects_overview.md](01_query_objects_overview.md)**
   - Visión general de la arquitectura
   - Objetivos del diseño
   - Componentes principales
   - Ventajas del diseño

2. **[02_operators.md](02_operators.md)**
   - Enum `Operator` (operadores de comparación)
   - Enum `LogicalOperator` (AND, OR, NOT)
   - Ejemplos de uso de cada operador
   - Validaciones por operador

3. **[03_field_kind.md](03_field_kind.md)**
   - Enum `FieldKind` (tipos de datos)
   - Propósito y uso de cada tipo
   - Casting automático
   - Por qué no se incluyen ciertos tipos

4. **[04_filter_condition.md](04_filter_condition.md)**
   - Clase `FilterCondition`
   - Atributos y validaciones
   - Ejemplos de uso
   - Casos de error comunes

5. **[05_query_filter.md](05_query_filter.md)**
   - Clase `QueryFilter` (objeto principal)
   - Métodos y atributos
   - Fluent API (encadenamiento)
   - Ejemplos completos

6. **[06_usage_examples.md](06_usage_examples.md)**
   - Casos de uso comunes
   - Integración con FastAPI
   - Endpoints de ejemplo
   - Casos avanzados

7. **[07_implementation_guide.md](07_implementation_guide.md)**
   - Guía de implementación
   - Archivos a crear
   - Próximos pasos
   - Testing y seguridad

## Resumen Rápido

### Objetos Principales

- **`FilterCondition`**: Condición individual de filtro
- **`QueryFilter`**: Objeto que agrupa condiciones, paginación y ordenamiento

### Enums de Soporte

- **`Operator`**: EQ, NE, GT, GTE, LT, LTE, IN, NOT_IN, LIKE, ILIKE, REGEX, IS_NULL, IS_NOT_NULL, BETWEEN
- **`LogicalOperator`**: AND, OR, NOT
- **`FieldKind`**: STRING, INTEGER, FLOAT, BOOLEAN, UUID

### Ejemplo Básico

```python
from domain.query import QueryFilter, Operator, FieldKind

# Crear query
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
query.set_pagination(limit=50, offset=0)
query.set_order("created_at", desc=True)

# Usar en repositorio
users = await user_repository.read_many(query)
```

## Arquitectura

```
domain/query/                    # Objetos de parametrización (agnósticos de BD)
├── operators.py                 # Enums de operadores
├── field_kind.py                # Enum de tipos de datos
└── query_filter.py              # FilterCondition, QueryFilter

infrastructure/repositories/     # Implementaciones específicas
└── sqlalchemy/
    └── query_parser.py          # Convierte QueryFilter → SQL
```

## Principios de Diseño

1. **Agnóstico de BD**: QueryFilter no depende de PostgreSQL ni SQLAlchemy
2. **Type Safety**: FieldKind garantiza tipos correctos
3. **Flexible**: Soporta operadores simples y complejos
4. **Extensible**: Fácil agregar nuevos operadores
5. **Testeable**: Objetos simples sin dependencias externas
6. **DDD-compliant**: Separación clara entre dominio e infraestructura

## Estado Actual

✅ **Completado**: Documentación de planning
⏳ **Pendiente**: Implementación del código

## Próximos Pasos

1. Implementar objetos de query en `domain/query/`
2. Crear interface `IRepository[T]`
3. Implementar parser SQLAlchemy
4. Crear repositorios concretos
5. Integrar con FastAPI

---

**Nota**: Esta documentación fue creada como parte del proceso de planning antes de la implementación del código.
