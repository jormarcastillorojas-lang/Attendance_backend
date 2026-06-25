# Infrastructure Layer - Arquitectura

Esta carpeta contiene la documentación completa de la **capa de infraestructura** del proyecto de backend de asistencia.

## Objetivo

La capa de infraestructura contiene las **implementaciones concretas** de las interfaces definidas en la capa de dominio, usando tecnologías específicas:
- SQLAlchemy (ORM async)
- PostgreSQL (base de datos)
- asyncpg (driver async)

## Índice de Documentos

1. **[01_sqlalchemy_models.md](01_sqlalchemy_models.md)**
   - Modelos SQLAlchemy (ORM)
   - Mapeo a tablas PostgreSQL
   - Definición de columnas y constraints

2. **[02_query_parser.md](02_query_parser.md)**
   - Conversión de `QueryFilter` a SQLAlchemy
   - Mapeo de operadores
   - Construcción de WHERE clauses

3. **[03_generic_repository.md](03_generic_repository.md)**
   - Implementación genérica única de `Repository[T]`
   - Uso de `from_dict()` y `to_dict()`
   - Manejo de excepciones

4. **[04_database_connection.md](04_database_connection.md)**
   - Engine async de SQLAlchemy
   - Session factory
   - Connection pooling
   - Dependency injection para FastAPI

5. **[05_configuration.md](05_configuration.md)**
   - Settings con Pydantic
   - Variables de entorno
   - Database URL

## Estructura de la Capa de Infraestructura

```
infrastructure/
├── __init__.py
├── orm/                                    # SQLAlchemy models
│   ├── __init__.py
│   ├── base.py                             # Base declarativa
│   ├── user_table.py                       # UserTable
│   ├── classroom_table.py                  # ClassroomTable
│   ├── rol_table.py                        # RolTable
│   └── ...                                 # Todos los modelos
├── database/                               # Gestión de conexiones
│   ├── __init__.py
│   ├── engine.py                           # Async engine
│   └── session.py                          # Session factory + get_db()
└── repositories/
    └── sqlalchemy/
        ├── __init__.py
        ├── query_parser.py                 # QueryFilter → SQLAlchemy
        └── sqlalchemy_repository.py        # Repositorio genérico ÚNICO

config/
├── __init__.py
└── settings.py                             # Configuración con Pydantic

.env                                        # Variables de entorno
.env.example                                # Ejemplo de .env
```

## Principios de Diseño

### 1. Implementa Interfaces del Dominio
La infraestructura implementa las interfaces definidas en el dominio:
- `Repository[T]` → `SQLAlchemyRepository[T, M]`

### 2. Un Solo Repositorio Genérico
- **NO** hay repositorios específicos (UserRepository, ClassroomRepository, etc.)
- **SÍ** hay un solo `SQLAlchemyRepository[T, M]` que funciona para todas las entidades

### 3. Usa from_dict() y to_dict()
- Mapeo Entity ↔ Table usando los métodos estándar
- No hay métodos custom de mapeo

### 4. Async Todo el Camino
- Engine async
- Sessions async
- Queries async

## Flujo de Datos

```
┌─────────────────────────────────────────┐
│         FastAPI Endpoint                │
│         (Capa de Aplicación)            │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│    SQLAlchemyRepository[User, UserTable]│
│         (Infraestructura)               │
│  - Recibe QueryFilter                   │
│  - Usa QueryParser                      │
│  - Ejecuta query en BD                  │
│  - Convierte Table → Entity             │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│         PostgreSQL Database             │
│         (Almacenamiento)                │
└─────────────────────────────────────────┘
```

## Decisiones de Diseño

### ✅ Decisiones Tomadas

1. **Modelos SQLAlchemy**: Sufijo `Table` (ej: `UserTable`)
2. **Sin relaciones**: Solo foreign keys, no `relationship()`
3. **Timestamps manuales**: No defaults automáticos en SQLAlchemy
4. **Repositorio único**: `SQLAlchemyRepository[T, M]` genérico
5. **Mapeo estándar**: Usa `from_dict()` y `to_dict()`
6. **Pool de conexiones**: 20 conexiones por defecto
7. **Logging SQL**: Configurable via `SQL_ECHO` en settings
8. **read() retorna lista**: SIEMPRE `List[T]`, nunca una sola entidad

### ❌ Descartado

1. ❌ Repositorios específicos por entidad
2. ❌ Métodos custom de mapeo
3. ❌ Relaciones SQLAlchemy (`relationship()`)
4. ❌ Timestamps automáticos en modelos
5. ❌ Método `read_many()` separado

## Ventajas de esta Arquitectura

✅ **Simple**: Un solo repositorio para todas las entidades
✅ **Mantenible**: Menos código, más fácil de mantener
✅ **Consistente**: Mismo patrón para todas las entidades
✅ **Type-safe**: Genéricos garantizan tipos correctos
✅ **Testeable**: Fácil mockear el repositorio
✅ **Portable**: Cambiar de PostgreSQL a otra BD es trivial
✅ **Async**: Alta concurrencia sin bloqueos

## Tecnologías Utilizadas

- **SQLAlchemy 2.0+**: ORM async
- **asyncpg**: Driver PostgreSQL async
- **Pydantic Settings**: Configuración
- **Python 3.11+**: Type hints, async/await

## Próximos Pasos

Una vez implementada la capa de infraestructura:

1. Crear modelos SQLAlchemy para todas las tablas
2. Implementar query parser completo
3. Implementar repositorio genérico
4. Configurar conexión a BD
5. Integrar con FastAPI
6. Agregar tests de integración

---

**Nota**: Esta documentación fue creada como parte del proceso de planning antes de la implementación del código.
