# Dependency Injection - Inyección de Dependencias

## Definición

La inyección de dependencias es el patrón mediante el cual los servicios reciben sus dependencias (repositorios) desde el exterior, en lugar de crearlas internamente. Esto permite mayor testabilidad, flexibilidad y separación de responsabilidades.

## Principios de Diseño

1. **Constructor Injection**: Servicios reciben dependencias en `__init__`
2. **Factories en Config**: Funciones factory en `config/services_factory.py`
3. **Separación de responsabilidades**: Config ensambla, services ejecutan
4. **Testeable**: Fácil inyectar mocks en tests
5. **Centralizado**: Todo el wiring en un solo archivo

## Patrón: Constructor Injection

Los servicios reciben sus dependencias en el constructor:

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
        """
        Constructor con inyección de dependencias
        
        Las dependencias son inyectadas por el factory.
        El servicio NO crea sus propias dependencias.
        
        Args:
            user_repo: Repositorio de usuarios
            rol_repo: Repositorio de roles
        """
        self.user_repo = user_repo
        self.rol_repo = rol_repo
    
    # Métodos del servicio...
```

**Ventajas:**
- ✅ Explícito: Se ve claramente qué necesita el servicio
- ✅ Inmutable: Las dependencias no cambian después de la construcción
- ✅ Testeable: Fácil inyectar mocks

## Factory Functions

Las funciones factory están en `config/services_factory.py` y son responsables de:
- Crear repositorios con la sesión de BD
- Ensamblar servicios con sus repositorios
- Mantener el wiring centralizado

```python
# config/services_factory.py

"""
Factory functions para crear servicios con sus dependencias

Este archivo centraliza la configuración de cómo se ensamblan
los servicios de la aplicación.

Responsabilidades:
- Crear repositorios con sesión de BD
- Inyectar repositorios en servicios
- Mantener el wiring de dependencias
"""

from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.repositories.sqlalchemy.sqlalchemy_repository import SQLAlchemyRepository
from infrastructure.orm.user_table import UserTable
from infrastructure.orm.rol_table import RolTable
from infrastructure.orm.classroom_table import ClassroomTable
from infrastructure.orm.course_class_table import CourseClassTable
from infrastructure.orm.attendance_table import AttendanceTable
from infrastructure.orm.session_table import SessionTable
from models.user import User
from models.rol import Rol
from models.classroom import Classroom
from models.course_class import CourseClass
from models.attendance import Attendance
from models.session import Session
from services.user_service import UserService
from services.classroom_service import ClassroomService
from services.attendance_service import AttendanceService
from services.report_service import ReportService

# ========== USER SERVICE ==========

def create_user_service(session: AsyncSession) -> UserService:
    """
    Factory para UserService
    
    Crea UserService con sus repositorios necesarios:
    - user_repo: Para operaciones CRUD de usuarios
    - rol_repo: Para validar que los roles existen
    
    Args:
        session: Sesión async de SQLAlchemy
        
    Returns:
        UserService configurado con sus dependencias
    """
    # Crear repositorios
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
    
    # Ensamblar servicio
    return UserService(
        user_repo=user_repo,
        rol_repo=rol_repo
    )

# ========== CLASSROOM SERVICE ==========

def create_classroom_service(session: AsyncSession) -> ClassroomService:
    """
    Factory para ClassroomService
    
    Crea ClassroomService con múltiples repositorios para:
    - classroom_repo: Operaciones CRUD de classrooms
    - user_repo: Validar que teachers existen
    - course_class_repo: Validar que cursos existen
    
    Args:
        session: Sesión async de SQLAlchemy
        
    Returns:
        ClassroomService configurado con sus dependencias
    """
    classroom_repo = SQLAlchemyRepository[Classroom, ClassroomTable](
        session=session,
        entity_class=Classroom,
        table_class=ClassroomTable
    )
    
    user_repo = SQLAlchemyRepository[User, UserTable](
        session=session,
        entity_class=User,
        table_class=UserTable
    )
    
    course_class_repo = SQLAlchemyRepository[CourseClass, CourseClassTable](
        session=session,
        entity_class=CourseClass,
        table_class=CourseClassTable
    )
    
    return ClassroomService(
        classroom_repo=classroom_repo,
        user_repo=user_repo,
        course_class_repo=course_class_repo
    )

# ========== ATTENDANCE SERVICE ==========

def create_attendance_service(session: AsyncSession) -> AttendanceService:
    """
    Factory para AttendanceService
    
    Args:
        session: Sesión async de SQLAlchemy
        
    Returns:
        AttendanceService configurado con sus dependencias
    """
    attendance_repo = SQLAlchemyRepository[Attendance, AttendanceTable](
        session=session,
        entity_class=Attendance,
        table_class=AttendanceTable
    )
    
    session_repo = SQLAlchemyRepository[Session, SessionTable](
        session=session,
        entity_class=Session,
        table_class=SessionTable
    )
    
    user_repo = SQLAlchemyRepository[User, UserTable](
        session=session,
        entity_class=User,
        table_class=UserTable
    )
    
    return AttendanceService(
        attendance_repo=attendance_repo,
        session_repo=session_repo,
        user_repo=user_repo
    )

# ========== REPORT SERVICE (Transversal) ==========

def create_report_service(session: AsyncSession) -> ReportService:
    """
    Factory para ReportService (servicio transversal)
    
    ReportService necesita múltiples repositorios para generar
    reportes complejos que cruzan varias entidades.
    
    Args:
        session: Sesión async de SQLAlchemy
        
    Returns:
        ReportService configurado con sus dependencias
    """
    attendance_repo = SQLAlchemyRepository[Attendance, AttendanceTable](
        session=session,
        entity_class=Attendance,
        table_class=AttendanceTable
    )
    
    session_repo = SQLAlchemyRepository[Session, SessionTable](
        session=session,
        entity_class=Session,
        table_class=SessionTable
    )
    
    classroom_repo = SQLAlchemyRepository[Classroom, ClassroomTable](
        session=session,
        entity_class=Classroom,
        table_class=ClassroomTable
    )
    
    user_repo = SQLAlchemyRepository[User, UserTable](
        session=session,
        entity_class=User,
        table_class=UserTable
    )
    
    return ReportService(
        attendance_repo=attendance_repo,
        session_repo=session_repo,
        classroom_repo=classroom_repo,
        user_repo=user_repo
    )
```

## Integración con FastAPI

En la capa de aplicación, se crean dependencies de FastAPI que usan los factories:

```python
# application/dependencies.py

"""
Dependencies de FastAPI para inyectar servicios en endpoints

Estas funciones wrapper usan los factories de config/services_factory.py
para crear servicios con la sesión de BD del request.
"""

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from infrastructure.database.session import get_db
from config.services_factory import (
    create_user_service,
    create_classroom_service,
    create_attendance_service,
    create_report_service
)
from services.user_service import UserService
from services.classroom_service import ClassroomService
from services.attendance_service import AttendanceService
from services.report_service import ReportService

def get_user_service(
    session: AsyncSession = Depends(get_db)
) -> UserService:
    """
    Dependency de FastAPI para inyectar UserService
    
    Args:
        session: Sesión de BD (inyectada por FastAPI)
        
    Returns:
        UserService configurado
    """
    return create_user_service(session)

def get_classroom_service(
    session: AsyncSession = Depends(get_db)
) -> ClassroomService:
    """Dependency de FastAPI para inyectar ClassroomService"""
    return create_classroom_service(session)

def get_attendance_service(
    session: AsyncSession = Depends(get_db)
) -> AttendanceService:
    """Dependency de FastAPI para inyectar AttendanceService"""
    return create_attendance_service(session)

def get_report_service(
    session: AsyncSession = Depends(get_db)
) -> ReportService:
    """Dependency de FastAPI para inyectar ReportService"""
    return create_report_service(session)
```

## Uso en Endpoints

```python
# application/routers/users.py

from fastapi import APIRouter, Depends, HTTPException
from application.dependencies import get_user_service
from services.user_service import UserService
from services.exceptions import ServiceError

router = APIRouter(prefix="/users", tags=["users"])

@router.post("/")
async def create_user(
    data: CreateUserDTO,
    service: UserService = Depends(get_user_service)
):
    """
    Endpoint para crear usuario
    
    El servicio es inyectado automáticamente por FastAPI
    """
    # Convertir DTO a Input
    input = CreateUserInput(
        first_name=data.first_name,
        last_name=data.last_name,
        # ... otros campos
    )
    
    try:
        user = await service.create_user(input)
        return user.to_dict()
    except ServiceError as e:
        raise HTTPException(status_code=400, detail=e.to_dict())

@router.get("/")
async def list_users(
    limit: int = 100,
    offset: int = 0,
    service: UserService = Depends(get_user_service)
):
    """Endpoint para listar usuarios"""
    query = QueryFilter()
    query.set_pagination(limit=limit, offset=offset)
    
    users = await service.get_users(query)
    return [u.to_dict() for u in users]
```

## Testing

En tests, inyectar mocks directamente sin usar factories:

```python
# tests/services/test_user_service.py

import pytest
from unittest.mock import AsyncMock
from uuid import uuid4
from services.user_service import UserService
from services.inputs.user_inputs import CreateUserInput
from models.user import User
from models.rol import Rol

@pytest.mark.asyncio
async def test_create_user_success():
    """Test crear usuario exitosamente"""
    
    # Crear mocks de repositorios
    mock_user_repo = AsyncMock()
    mock_rol_repo = AsyncMock()
    
    # Configurar comportamiento de mocks
    mock_rol_repo.read.return_value = [Rol(...)]  # Rol existe
    mock_user_repo.read.return_value = []  # Email no existe
    mock_user_repo.create.return_value = User(
        id=uuid4(),
        email="test@example.com",
        # ... otros campos
    )
    
    # Inyectar mocks directamente (sin factory)
    service = UserService(
        user_repo=mock_user_repo,
        rol_repo=mock_rol_repo
    )
    
    # Ejecutar test
    input = CreateUserInput(
        first_name="Test",
        last_name="User",
        email="test@example.com",
        # ... otros campos
    )
    
    user = await service.create_user(input)
    
    # Verificar
    assert user.email == "test@example.com"
    mock_user_repo.create.assert_called_once()
    mock_rol_repo.read.assert_called_once()

@pytest.mark.asyncio
async def test_create_user_email_exists():
    """Test crear usuario con email existente"""
    
    mock_user_repo = AsyncMock()
    mock_rol_repo = AsyncMock()
    
    # Email ya existe
    mock_user_repo.read.return_value = [User(...)]
    
    service = UserService(
        user_repo=mock_user_repo,
        rol_repo=mock_rol_repo
    )
    
    input = CreateUserInput(email="existing@example.com", ...)
    
    # Debe lanzar ServiceError
    with pytest.raises(ServiceError) as exc_info:
        await service.create_user(input)
    
    assert exc_info.value.code == "USER_EMAIL_ALREADY_EXISTS"
```

## Flujo Completo

```
1. Request llega a FastAPI endpoint
   ↓
2. FastAPI ejecuta get_user_service(session)
   ↓
3. get_user_service() llama a create_user_service(session)
   ↓
4. create_user_service() crea repositorios y UserService
   ↓
5. UserService es inyectado en el endpoint
   ↓
6. Endpoint usa el servicio
   ↓
7. Al terminar el request, la sesión se cierra automáticamente
```

## Estructura de Archivos

```
config/
├── __init__.py
├── settings.py              # Configuración Pydantic
└── services_factory.py      # 🆕 Factory functions

services/
├── __init__.py
├── exceptions.py
├── errors.py
├── inputs/
├── user_service.py          # Recibe dependencias en __init__
├── classroom_service.py
└── ...

application/
├── dependencies.py          # Wrappers de FastAPI Depends
└── routers/
    ├── users.py
    └── ...
```

## Ventajas

✅ **Separación de responsabilidades**: Config ensambla, services ejecutan
✅ **Centralizado**: Todo el wiring en `config/services_factory.py`
✅ **Testeable**: Inyectar mocks sin factories
✅ **Flexible**: Fácil cambiar implementaciones de repositorios
✅ **Claro**: Se ve explícitamente cómo se construye cada servicio
✅ **Type-safe**: Type hints en factories y servicios
✅ **Reutilizable**: Misma sesión para todos los repositorios del servicio

## Consideraciones

### ⚠️ Una Sesión por Request

Cada request tiene su propia sesión de BD:

```python
# ✅ BIEN - Nueva sesión por request
@router.post("/users")
async def create_user(
    service: UserService = Depends(get_user_service)  # Nueva sesión
):
    pass

# ❌ MAL - Reusar sesión entre requests
global_service = create_user_service(global_session)  # NO hacer esto
```

### ⚠️ Factories NO son Singletons

Los factories crean una **nueva instancia** del servicio cada vez:

```python
# Cada llamada crea un nuevo servicio
service1 = create_user_service(session)
service2 = create_user_service(session)
# service1 != service2 (diferentes instancias)
```

### ⚠️ Repositorios Comparten Sesión

Todos los repositorios de un servicio comparten la misma sesión:

```python
def create_classroom_service(session: AsyncSession) -> ClassroomService:
    # Todos usan la MISMA sesión
    classroom_repo = SQLAlchemyRepository(..., session=session)
    user_repo = SQLAlchemyRepository(..., session=session)
    course_repo = SQLAlchemyRepository(..., session=session)
    
    return ClassroomService(
        classroom_repo=classroom_repo,
        user_repo=user_repo,
        course_class_repo=course_repo
    )
```

## Resumen

- **Constructor Injection**: Servicios reciben dependencias en `__init__`
- **Factories en Config**: `config/services_factory.py` centraliza el wiring
- **FastAPI Dependencies**: Wrappers en `application/dependencies.py`
- **Testing**: Inyectar mocks directamente sin factories
- **Una sesión por request**: Cada request tiene su propia sesión
- **Type-safe**: Type hints en todo el flujo
- **Separación clara**: Config ensambla, services ejecutan, application expone
