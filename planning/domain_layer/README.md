# Domain Layer - Arquitectura

Esta carpeta contiene la documentación completa de la **capa de dominio** del proyecto de backend de asistencia.

## Objetivo

La capa de dominio es el **corazón del sistema** y contiene:
- Entidades de negocio
- Reglas de negocio
- Interfaces de repositorio
- Excepciones de dominio

**Principio fundamental**: Esta capa es **completamente agnóstica de tecnología**. No conoce PostgreSQL, FastAPI, SQLAlchemy ni ninguna implementación específica.

## Índice de Documentos

1. **[01_entity_base_class.md](01_entity_base_class.md)**
   - Clase base `Entity` para todas las entidades
   - Métodos `from_dict()` y `to_dict()`
   - Implementación en entidades existentes

2. **[02_repository_interface.md](02_repository_interface.md)**
   - Clase abstracta `Repository[T]`
   - Métodos CRUD genéricos
   - Uso de `QueryFilter`
   - Manejo de excepciones

3. **[03_domain_exceptions.md](03_domain_exceptions.md)**
   - Excepciones de dominio
   - `EntityNotFoundError`
   - `DuplicateEntityError`
   - `ValidationError`

4. **[04_implementation_examples.md](04_implementation_examples.md)**
   - Ejemplos de implementación
   - Uso de entidades con `from_dict/to_dict`
   - Uso de repositorios
   - Manejo de excepciones

## Estructura de la Capa de Dominio

```
domain/
├── __init__.py
├── entities/
│   ├── __init__.py
│   └── entity.py               # Clase base Entity
├── query/                      # Query library (ya planeado)
│   ├── __init__.py
│   ├── operators.py
│   ├── field_kind.py
│   └── query_filter.py
├── repositories/
│   ├── __init__.py
│   └── repository.py           # Clase abstracta Repository[T]
└── exceptions.py               # Excepciones de dominio

models/                         # Entidades del dominio
├── __init__.py
├── enums.py
├── user.py                     # Hereda de Entity
├── classroom.py                # Hereda de Entity
└── ...                         # Todas heredan de Entity
```

## Principios de Diseño

### 1. Independencia de Tecnología
La capa de dominio NO depende de:
- ❌ PostgreSQL
- ❌ SQLAlchemy
- ❌ FastAPI
- ❌ Pydantic
- ❌ Ninguna librería de infraestructura

### 2. Entidades Puras
- Dataclasses simples sin validación
- Solo tipos primitivos (str, int, float, bool, UUID)
- Implementan métodos `from_dict()` y `to_dict()`
- Sin lógica de negocio compleja

### 3. Repository Pattern
- Interface genérica `Repository[T]`
- Métodos CRUD estándar
- Usa `QueryFilter` para consultas
- Lanza excepciones en vez de retornar `None`

### 4. Excepciones Explícitas
- Excepciones específicas de dominio
- Mensajes claros y descriptivos
- Facilitan manejo de errores en capas superiores

## Flujo de Datos

```
┌─────────────────────────────────────────┐
│         Capa de Aplicación              │
│         (FastAPI endpoints)             │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│         Capa de Dominio                 │
│  - Entity (base class)                  │
│  - Repository[T] (interface)            │
│  - QueryFilter                          │
│  - Excepciones                          │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│      Capa de Infraestructura            │
│  - SQLAlchemy models                    │
│  - Repository implementations           │
│  - Database connection                  │
└─────────────────────────────────────────┘
```

## Decisiones de Diseño

### ✅ Decisiones Tomadas

1. **Entidades**: Dataclasses puros sin validación
2. **Tipos**: Solo primitivos (no Value Objects)
3. **Serialización**: `from_dict()` y `to_dict()` en clase base
4. **Repositorio**: Una sola clase genérica `Repository[T]`
5. **Retornos**: Tipos simples (`List[T]`, no wrappers)
6. **Errores**: Lanzar excepciones (no `Optional`)
7. **Métodos**: Solo CRUD básico (no métodos específicos)
8. **Prefijos**: Sin prefijo 'I' en clases abstractas

### ❌ Descartado

1. ❌ Value Objects
2. ❌ Domain Services
3. ❌ Domain Events
4. ❌ Validaciones en entidades
5. ❌ Repositorios específicos por entidad
6. ❌ Métodos custom en repositorios
7. ❌ Unit of Work pattern
8. ❌ Transacciones explícitas

## Ventajas de esta Arquitectura

✅ **Simplicidad**: Diseño minimalista y fácil de entender
✅ **Testeable**: Entidades y repositorios fáciles de mockear
✅ **Portable**: Cambiar de PostgreSQL a MongoDB es trivial
✅ **Type-safe**: Genéricos de Python garantizan tipos correctos
✅ **Mantenible**: Separación clara de responsabilidades
✅ **Extensible**: Fácil agregar nuevas entidades y repositorios

## Próximos Pasos

Una vez implementada la capa de dominio:

1. Implementar capa de infraestructura (SQLAlchemy)
2. Implementar parseo de `QueryFilter` a SQL
3. Crear repositorios concretos
4. Integrar con FastAPI
5. Agregar tests unitarios

---

**Nota**: Esta documentación fue creada como parte del proceso de planning antes de la implementación del código.
