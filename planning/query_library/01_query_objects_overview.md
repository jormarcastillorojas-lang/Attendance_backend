# Query Objects - Propuesta de Arquitectura

## Objetivo

Diseñar objetos de parametrización de consultas genéricos y agnósticos de la base de datos que permitan:
- Filtrado flexible con múltiples operadores
- Paginación
- Ordenamiento
- Type safety con tipos de datos explícitos
- Soporte para operadores lógicos (AND, OR, NOT)

## Componentes Principales

### 1. FilterCondition
Representa una condición de filtro individual.

### 2. QueryFilter
Objeto principal que agrupa condiciones, paginación y ordenamiento.

### 3. Enums de Soporte
- **Operator**: Operadores de comparación
- **LogicalOperator**: Operadores lógicos
- **FieldKind**: Tipos de datos

## Estructura de Archivos

```
domain/
└── query/
    ├── __init__.py
    ├── operators.py         # Operator, LogicalOperator
    ├── field_kind.py        # FieldKind
    └── query_filter.py      # FilterCondition, QueryFilter
```

## Ventajas del Diseño

✅ **Agnóstico de BD**: No depende de PostgreSQL, SQLAlchemy, ni ninguna tecnología específica
✅ **Type Safety**: FieldKind garantiza conversión correcta de tipos
✅ **Flexible**: Soporta operadores simples y complejos
✅ **Extensible**: Fácil agregar nuevos operadores
✅ **Testeable**: Objetos simples fáciles de mockear
✅ **Reutilizable**: Mismo QueryFilter para PostgreSQL, MongoDB, etc.

## Flujo de Uso

```
1. Usuario crea QueryFilter
2. Agrega FilterCondition(s)
3. Configura paginación/ordenamiento
4. Pasa QueryFilter al repositorio
5. Repositorio parsea QueryFilter a sintaxis específica de BD
6. Ejecuta query y retorna resultados
```
