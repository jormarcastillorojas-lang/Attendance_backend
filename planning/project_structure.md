# Project Structure - Estructura de Archivos del Proyecto

## Descripción

Este documento define la estructura de archivos del proyecto de backend de asistencia, basándose en las capas arquitectónicas que hemos planeado hasta ahora.

## Estructura Completa

```
attendance_backend/
│
├── main.py                           # Entry point de FastAPI
├── requirements.txt                  # Dependencias Python
├── .env                             # Variables de entorno (gitignored)
├── .env.example                     # Ejemplo de variables de entorno
├── .gitignore
├── README.md
│
├── config/                          # 🔧 Capa de Configuración
│   ├── __init__.py
│   ├── settings.py                  # Pydantic Settings (DB_HOST, DB_PORT, etc.)
│   └── services_factory.py          # Factory functions para servicios
│
├── domain/                          # 🎯 Capa de Dominio
│   ├── __init__.py
│   │
│   ├── entities/                    # Entidades base
│   │   ├── __init__.py
│   │   └── entity.py                # Clase abstracta Entity
│   │
│   ├── repositories/                # Interfaces de repositorios
│   │   ├── __init__.py
│   │   └── repository.py            # Clase abstracta Repository[T]
│   │
│   ├── exceptions/                  # Excepciones de dominio
│   │   ├── __init__.py
│   │   └── domain_exceptions.py     # DomainException, EntityNotFoundError, etc.
│   │
│   └── query/                       # Query objects
│       ├── __init__.py
│       ├── operators.py             # Operator, LogicalOperator enums
│       ├── field_kind.py            # FieldKind enum
│       ├── filter_condition.py      # FilterCondition dataclass
│       └── query_filter.py          # QueryFilter dataclass
│
├── models/                          # 📦 Entidades Concretas del Dominio
│   ├── __init__.py
│   ├── enums.py                     # ClassroomStatus, AttendanceStatus, etc.
│   ├── user.py                      # User entity
│   ├── rol.py                       # Rol entity
│   ├── classroom.py                 # Classroom entity
│   ├── course_class.py              # CourseClass entity
│   ├── student_classroom.py         # StudentClassroom entity
│   ├── session.py                   # Session entity
│   ├── attendance.py                # Attendance entity
│   ├── token.py                     # Token entity
│   └── delegation.py                # Delegation entity
│
├── infrastructure/                  # 🏗️ Capa de Infraestructura
│   ├── __init__.py
│   │
│   ├── orm/                         # SQLAlchemy Tables (ORM)
│   │   ├── __init__.py
│   │   ├── base.py                  # Base declarativa
│   │   ├── user_table.py            # UserTable
│   │   ├── rol_table.py             # RolTable
│   │   ├── classroom_table.py       # ClassroomTable
│   │   ├── course_class_table.py    # CourseClassTable
│   │   ├── student_classroom_table.py
│   │   ├── session_table.py         # SessionTable
│   │   ├── attendance_table.py      # AttendanceTable
│   │   ├── token_table.py           # TokenTable
│   │   └── delegation_table.py      # DelegationTable
│   │
│   ├── database/                    # Gestión de conexiones
│   │   ├── __init__.py
│   │   ├── engine.py                # Async engine, init_engine()
│   │   └── session.py               # Session factory, get_db()
│   │
│   └── repositories/
│       └── sqlalchemy/
│           ├── __init__.py
│           ├── query_parser.py      # SQLAlchemyQueryParser
│           └── sqlalchemy_repository.py  # SQLAlchemyRepository[T, M]
│
├── services/                        # 💼 Capa de Servicios
│   ├── __init__.py
│   ├── exceptions.py                # ServiceError
│   ├── errors.py                    # Catálogo de errores (USER_NOT_FOUND, etc.)
│   │
│   ├── inputs/                      # Input objects
│   │   ├── __init__.py
│   │   ├── base.py                  # BaseInput
│   │   ├── user_inputs.py           # CreateUserInput, UpdateUserInput
│   │   ├── rol_inputs.py
│   │   ├── classroom_inputs.py
│   │   ├── course_class_inputs.py
│   │   ├── student_classroom_inputs.py
│   │   ├── session_inputs.py
│   │   ├── attendance_inputs.py
│   │   ├── token_inputs.py
│   │   └── delegation_inputs.py
│   │
│   ├── user_service.py              # UserService
│   ├── rol_service.py               # RolService
│   ├── classroom_service.py         # ClassroomService
│   ├── course_class_service.py      # CourseClassService
│   ├── student_classroom_service.py # StudentClassroomService
│   ├── session_service.py           # SessionService
│   ├── attendance_service.py        # AttendanceService
│   ├── token_service.py             # TokenService
│   ├── delegation_service.py        # DelegationService
│   └── report_service.py            # ReportService (transversal)
│
└── planning/                        # 📚 Documentación de Planning
    ├── project_structure.md         # Este archivo
    ├── query_library/               # Documentación de Query Objects
    ├── domain_layer/                # Documentación de Domain Layer
    ├── infrastructure_layer/        # Documentación de Infrastructure Layer
    └── services_layer/              # Documentación de Services Layer
```

---

## Desglose por Capa

### 1. Config Layer (`config/`)

**Responsabilidad**: Configuración de la aplicación y ensamblaje de dependencias.

```
config/
├── __init__.py
├── settings.py              # Configuración con Pydantic
└── services_factory.py      # Factories para crear servicios
```

**Archivos clave:**
- `settings.py`: Variables de entorno (DB_HOST, DB_PORT, POOL_SIZE, etc.)
- `services_factory.py`: `create_user_service()`, `create_classroom_service()`, etc.

**Documentación**: `planning/infrastructure_layer/05_configuration.md`

---

### 2. Domain Layer (`domain/`)

**Responsabilidad**: Interfaces, abstracciones y objetos de dominio puros (agnósticos de tecnología).

```
domain/
├── entities/
│   └── entity.py            # Clase abstracta Entity con from_dict/to_dict
├── repositories/
│   └── repository.py        # Clase abstracta Repository[T]
├── exceptions/
│   └── domain_exceptions.py # Excepciones de dominio
└── query/
    ├── operators.py         # Enums de operadores
    ├── field_kind.py        # Enum de tipos de datos
    ├── filter_condition.py  # FilterCondition
    └── query_filter.py      # QueryFilter
```

**Archivos clave:**
- `entity.py`: Clase base para todas las entidades con `from_dict()` y `to_dict()`
- `repository.py`: Interface genérica `Repository[T]` con métodos CRUD
- `query_filter.py`: Objeto principal para parametrizar consultas
- `domain_exceptions.py`: `EntityNotFoundError`, `DuplicateEntityError`, `ValidationError`

**Documentación**: 
- `planning/domain_layer/`
- `planning/query_library/`

---

### 3. Models (`models/`)

**Responsabilidad**: Entidades concretas del dominio (dataclasses que heredan de `Entity`).

```
models/
├── __init__.py
├── enums.py                 # Enums compartidos
├── user.py                  # @dataclass User(Entity)
├── rol.py
├── classroom.py
├── course_class.py
├── student_classroom.py
├── session.py
├── attendance.py
├── token.py
└── delegation.py
```

**Características:**
- Dataclasses con type hints
- Heredan de `Entity`
- Solo atributos y constructor
- Implementan `from_dict()` y `to_dict()` (heredados)
- Timestamps como integers (epoch time)
- UUIDs como tipo `UUID` de Python

**Documentación**: `planning/domain_layer/01_entity_base_class.md`

---

### 4. Infrastructure Layer (`infrastructure/`)

**Responsabilidad**: Implementaciones concretas usando tecnologías específicas (SQLAlchemy, PostgreSQL).

```
infrastructure/
├── orm/                     # SQLAlchemy Tables
│   ├── base.py              # Base declarativa
│   ├── user_table.py        # class UserTable(Base)
│   └── ...                  # Todos los *_table.py
├── database/                # Gestión de BD
│   ├── engine.py            # Async engine
│   └── session.py           # Session factory
└── repositories/
    └── sqlalchemy/
        ├── query_parser.py  # QueryFilter → SQLAlchemy
        └── sqlalchemy_repository.py  # Repositorio genérico
```

**Archivos clave:**
- `base.py`: `class Base(DeclarativeBase)`
- `*_table.py`: Modelos SQLAlchemy (ej: `class UserTable(Base)`)
- `engine.py`: `init_engine()`, `dispose_engine()`, `get_engine()`
- `session.py`: `AsyncSessionLocal`, `get_db()`
- `query_parser.py`: `SQLAlchemyQueryParser` convierte `QueryFilter` a queries SQLAlchemy
- `sqlalchemy_repository.py`: `SQLAlchemyRepository[T, M]` implementación genérica única

**Características:**
- Modelos con sufijo `Table` (ej: `UserTable`)
- Sin relaciones SQLAlchemy (`relationship()`)
- Timestamps manuales (no defaults automáticos)
- Pool de conexiones: 20 + 10 overflow
- Un solo repositorio genérico para todas las entidades

**Documentación**: `planning/infrastructure_layer/`

---

### 5. Services Layer (`services/`)

**Responsabilidad**: Lógica de negocio, validaciones, orquestación de repositorios.

```
services/
├── exceptions.py            # ServiceError
├── errors.py                # Catálogo de errores
├── inputs/                  # Input objects
│   ├── base.py              # BaseInput
│   ├── user_inputs.py       # CreateUserInput, UpdateUserInput
│   └── ...
├── user_service.py          # class UserService
├── classroom_service.py
└── ...
```

**Archivos clave:**
- `exceptions.py`: Clase `ServiceError` única
- `errors.py`: Funciones que retornan `ServiceError` (ej: `USER_NOT_FOUND()`)
- `base.py`: `BaseInput` con `to_dict()` y `from_dict()`
- `*_inputs.py`: Inputs por entidad (ej: `CreateUserInput`, `UpdateUserInput`)
- `*_service.py`: Servicios por entidad (ej: `UserService`)

**Características:**
- Servicios reciben repositorios en `__init__` (constructor injection)
- Métodos de lectura usan `QueryFilter`, retornan `List[Entity]`
- Métodos de escritura usan `Input` objects, lanzan `ServiceError`
- Helpers privados con prefijo `_`
- Errores con mensajes estáticos (i18n-ready)
- Sin transacciones explícitas

**Documentación**: `planning/services_layer/`

---

## Flujo de Dependencias

```
Config (ensambla)
    ↓
Services (lógica de negocio)
    ↓
Domain (interfaces) ← Infrastructure (implementa)
    ↓
Models (entidades concretas)
```

**Reglas:**
- Domain NO depende de nadie (puro)
- Infrastructure depende de Domain y Models
- Services depende de Domain y Models
- Config depende de Services, Infrastructure y Models

---

## Nomenclatura

### Entidades
- **Entities**: `User`, `Classroom` (sin sufijo)
- Ubicación: `models/user.py`
- Clase: `@dataclass class User(Entity)`

### Tables (ORM)
- **Tables**: `UserTable`, `ClassroomTable` (sufijo `Table`)
- Ubicación: `infrastructure/orm/user_table.py`
- Clase: `class UserTable(Base)`

### Services
- **Services**: `UserService`, `ClassroomService` (sufijo `Service`)
- Ubicación: `services/user_service.py`
- Clase: `class UserService`

### Inputs
- **Inputs**: `CreateUserInput`, `UpdateUserInput` (sufijo `Input`)
- Ubicación: `services/inputs/user_inputs.py`
- Clase: `@dataclass class CreateUserInput(BaseInput)`

### Repositories
- **Interface**: `Repository[T]`
- **Implementación**: `SQLAlchemyRepository[T, M]`
- Un solo repositorio genérico (no específicos por entidad)

---

## Patrones de Implementación

### Entity (Dataclass)

```python
# models/user.py

from dataclasses import dataclass
from uuid import UUID
from domain.entities.entity import Entity

@dataclass
class User(Entity):
    id: UUID
    first_name: str
    last_name: str
    email: str
    # ... otros campos
    created_at: int
    updated_at: int
```

### Table (SQLAlchemy)

```python
# infrastructure/orm/user_table.py

from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base

class UserTable(Base):
    __tablename__ = "user"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    # ... otros campos
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
```

### Service

```python
# services/user_service.py

from domain.repositories.repository import Repository
from models.user import User
from models.rol import Rol

class UserService:
    def __init__(
        self,
        user_repo: Repository[User],
        rol_repo: Repository[Rol]
    ):
        self.user_repo = user_repo
        self.rol_repo = rol_repo
    
    async def create_user(self, input: CreateUserInput) -> User:
        # Lógica de negocio...
        pass
```

### Factory

```python
# config/services_factory.py

from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.repositories.sqlalchemy.sqlalchemy_repository import SQLAlchemyRepository
from infrastructure.orm.user_table import UserTable
from models.user import User
from services.user_service import UserService

def create_user_service(session: AsyncSession) -> UserService:
    user_repo = SQLAlchemyRepository[User, UserTable](
        session=session,
        entity_class=User,
        table_class=UserTable
    )
    
    rol_repo = SQLAlchemyRepository[Rol, RolTable](
        session=session,
        entity_class=Rol,
        table_class=RolTable
    )
    
    return UserService(
        user_repo=user_repo,
        rol_repo=rol_repo
    )
```

---

## Archivos de Configuración

### `.env`

```env
# Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=attendance_db
DB_USER=postgres
DB_PASSWORD=your_password

# Application
DEBUG=true
APP_NAME=Attendance Control API
APP_VERSION=1.0.0

# SQLAlchemy
SQL_ECHO=true
POOL_SIZE=20
MAX_OVERFLOW=10
```

### `.env.example`

Copia de `.env` sin valores sensibles, para compartir en el repositorio.

### `requirements.txt`

```txt
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
sqlalchemy>=2.0.0
asyncpg>=0.29.0
pydantic>=2.5.0
pydantic-settings>=2.1.0
python-dotenv>=1.0.0
alembic>=1.13.0
```

---

## Ventajas de esta Estructura

✅ **Separación clara de capas**: Cada capa tiene su responsabilidad
✅ **Dependencias unidireccionales**: Fácil de entender y mantener
✅ **Testeable**: Cada capa se puede testear independientemente
✅ **Escalable**: Fácil agregar nuevas entidades y servicios
✅ **Mantenible**: Estructura consistente y predecible
✅ **Type-safe**: Type hints en todo el código
✅ **Flexible**: Fácil cambiar implementaciones

---

## Próximos Pasos

Una vez implementadas estas capas:

1. ✅ Implementar Domain Layer (entities, repository interface, query objects)
2. ✅ Implementar Models (entidades concretas)
3. ✅ Implementar Infrastructure Layer (SQLAlchemy tables, repositorio, conexiones)
4. ✅ Implementar Services Layer (servicios, inputs, errores)
5. ✅ Configurar factories en Config Layer
6. ⏳ Planear Application Layer (FastAPI endpoints, DTOs)
7. ⏳ Planear Testing Strategy
8. ⏳ Implementar Application Layer
9. ⏳ Implementar Tests

---

**Nota**: Esta estructura está basada en la documentación de planning creada hasta ahora. Se actualizará cuando se planeen las capas restantes (Application Layer, Testing).
