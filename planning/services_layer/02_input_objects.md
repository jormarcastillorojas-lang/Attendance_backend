# Input Objects - Objetos de Entrada para Servicios

## Definición

Los **Input objects** son objetos estructurados que encapsulan los datos de entrada para operaciones de escritura en los servicios. Son similares a los Input types de GraphQL.

## Principios de Diseño

1. **Sufijo `Input`**: Todos los inputs terminan en `Input`
2. **Métodos de conversión**: `to_dict()` y `from_dict()` para interoperabilidad
3. **Dataclasses**: Usar `@dataclass` para simplicidad
4. **Inmutables para Create**: Todos los campos requeridos
5. **Opcionales para Update**: Campos opcionales con `Optional[T]`
6. **Sin validación compleja**: Solo estructura de datos

## Estructura Base

```python
# services/inputs/base.py

from dataclasses import dataclass, asdict
from typing import Dict, Any, TypeVar

T = TypeVar('T')

@dataclass
class BaseInput:
    """
    Clase base para todos los Input objects
    
    Proporciona métodos estándar de conversión
    """
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el input a diccionario
        
        Útil para pasar datos a repositorios o crear entidades
        
        Returns:
            Diccionario con todos los campos del input
            
        Example:
            input = CreateUserInput(...)
            data = input.to_dict()
            # {"first_name": "John", "last_name": "Doe", ...}
        """
        return asdict(self)
    
    @classmethod
    def from_dict(cls: type[T], data: Dict[str, Any]) -> T:
        """
        Crea un input desde un diccionario
        
        Args:
            data: Diccionario con los datos
            
        Returns:
            Instancia del input
            
        Example:
            data = {"first_name": "John", "last_name": "Doe"}
            input = CreateUserInput.from_dict(data)
        """
        return cls(**data)
```

## Inputs para User

```python
# services/inputs/user_inputs.py

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from services.inputs.base import BaseInput

@dataclass
class CreateUserInput(BaseInput):
    """
    Input para crear un nuevo usuario
    
    Todos los campos son requeridos
    """
    first_name: str
    last_name: str
    documentation_id: str
    phone: str
    email: str
    password: str
    rol_id: UUID

@dataclass
class UpdateUserInput(BaseInput):
    """
    Input para actualizar un usuario existente
    
    Todos los campos son opcionales (solo se actualizan los proporcionados)
    """
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None

@dataclass
class ChangePasswordInput(BaseInput):
    """Input para cambiar contraseña"""
    old_password: str
    new_password: str
```

## Inputs para Classroom

```python
# services/inputs/classroom_inputs.py

from dataclasses import dataclass
from typing import Optional
from uuid import UUID
from services.inputs.base import BaseInput
from models.enums import ClassroomStatus

@dataclass
class CreateClassroomInput(BaseInput):
    """Input para crear un classroom"""
    name: str
    description: str
    course_class_id: UUID
    teacher_id: UUID
    start_date: int
    end_date: int

@dataclass
class UpdateClassroomInput(BaseInput):
    """Input para actualizar un classroom"""
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[int] = None
    end_date: Optional[int] = None
    status: Optional[ClassroomStatus] = None

@dataclass
class EnrollStudentInput(BaseInput):
    """Input para inscribir estudiante en classroom"""
    student_id: UUID
    classroom_id: UUID
```

## Inputs para Attendance

```python
# services/inputs/attendance_inputs.py

from dataclasses import dataclass
from uuid import UUID
from services.inputs.base import BaseInput
from models.enums import AttendanceStatus

@dataclass
class RegisterAttendanceInput(BaseInput):
    """Input para registrar asistencia"""
    student_id: UUID
    session_id: UUID
    status: AttendanceStatus

@dataclass
class UpdateAttendanceInput(BaseInput):
    """Input para actualizar asistencia"""
    status: AttendanceStatus
```

## Uso en Servicios

### Conversión Input → Dict → Entity

```python
# services/user_service.py

from uuid import uuid4
import time
from services.inputs.user_inputs import CreateUserInput, UpdateUserInput

class UserService:
    async def create_user(self, input: CreateUserInput) -> User:
        """
        Crea usuario usando input
        
        Proceso:
        1. Validar reglas de negocio
        2. Convertir input a dict
        3. Agregar campos adicionales (id, timestamps)
        4. Crear entidad desde dict
        5. Guardar en repositorio
        """
        # Reglas de negocio...
        # (verificar rol existe, email único, etc.)
        
        # Convertir input a dict
        user_data = input.to_dict()
        
        # Agregar campos adicionales
        user_data.update({
            "id": uuid4(),
            "created_by": uuid4(),  # TODO: obtener del contexto
            "updated_by": uuid4(),
            "created_at": int(time.time()),
            "updated_at": int(time.time())
        })
        
        # Crear entidad desde dict
        new_user = User.from_dict(user_data)
        
        # Guardar
        return await self.user_repo.create(new_user)
    
    async def update_user(self, user_id: UUID, input: UpdateUserInput) -> User:
        """
        Actualiza usuario usando input
        
        Proceso:
        1. Obtener usuario actual
        2. Convertir input a dict
        3. Aplicar solo campos no-None
        4. Actualizar timestamps
        5. Crear entidad actualizada
        6. Guardar
        """
        # Obtener usuario actual
        current_user = await self.get_user_by_id(user_id)
        
        # Convertir usuario actual a dict
        user_data = current_user.to_dict()
        
        # Convertir input a dict
        input_data = input.to_dict()
        
        # Aplicar solo campos que no son None
        for key, value in input_data.items():
            if value is not None:
                user_data[key] = value
        
        # Actualizar timestamp
        user_data["updated_at"] = int(time.time())
        user_data["updated_by"] = uuid4()  # TODO: contexto
        
        # Crear entidad actualizada
        updated_user = User.from_dict(user_data)
        
        # Guardar
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        return await self.user_repo.update(query, updated_user)
```

## Ventajas de los Inputs

### 1. Conversión Flexible

```python
# Input → Dict
data = input.to_dict()

# Dict → Input
input = CreateUserInput.from_dict(data)

# Input → Entity (via dict)
user_data = input.to_dict()
user_data["id"] = uuid4()
user = User.from_dict(user_data)
```

### 2. Type Safety

```python
# Type hints claros
async def create_user(self, input: CreateUserInput) -> User:
    # IDE sabe qué campos tiene input
    print(input.first_name)  # Autocompletado
```

### 3. Estructura Clara

```python
# Separación entre Create y Update
CreateUserInput  # Todos los campos requeridos
UpdateUserInput  # Campos opcionales
```

## Patrones de Uso

### Patrón 1: Create (todos los campos requeridos)

```python
@dataclass
class CreateUserInput(BaseInput):
    """Todos los campos requeridos"""
    first_name: str
    last_name: str
    email: str
    # ... sin defaults
```

### Patrón 2: Update (campos opcionales)

```python
@dataclass
class UpdateUserInput(BaseInput):
    """Campos opcionales con None como default"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
```

### Patrón 3: Action específica

```python
@dataclass
class ChangePasswordInput(BaseInput):
    """Input para acción específica"""
    old_password: str
    new_password: str

@dataclass
class EnrollStudentInput(BaseInput):
    """Input para inscribir estudiante"""
    student_id: UUID
    classroom_id: UUID
```

## Estructura de Archivos

```
services/
├── inputs/
│   ├── __init__.py
│   ├── base.py                 # BaseInput
│   ├── user_inputs.py          # CreateUserInput, UpdateUserInput, etc.
│   ├── classroom_inputs.py     # CreateClassroomInput, etc.
│   ├── attendance_inputs.py    # RegisterAttendanceInput, etc.
│   └── ...
```

## Exportación

```python
# services/inputs/__init__.py

from services.inputs.base import BaseInput
from services.inputs.user_inputs import (
    CreateUserInput,
    UpdateUserInput,
    ChangePasswordInput
)
from services.inputs.classroom_inputs import (
    CreateClassroomInput,
    UpdateClassroomInput,
    EnrollStudentInput
)
from services.inputs.attendance_inputs import (
    RegisterAttendanceInput,
    UpdateAttendanceInput
)

__all__ = [
    "BaseInput",
    # User
    "CreateUserInput",
    "UpdateUserInput",
    "ChangePasswordInput",
    # Classroom
    "CreateClassroomInput",
    "UpdateClassroomInput",
    "EnrollStudentInput",
    # Attendance
    "RegisterAttendanceInput",
    "UpdateAttendanceInput",
]
```

## Testing

```python
import pytest
from services.inputs.user_inputs import CreateUserInput
from uuid import uuid4

def test_create_user_input_to_dict():
    """Test conversión a dict"""
    input = CreateUserInput(
        first_name="John",
        last_name="Doe",
        documentation_id="12345",
        phone="+123456",
        email="john@example.com",
        password="hashed",
        rol_id=uuid4()
    )
    
    data = input.to_dict()
    
    assert data["first_name"] == "John"
    assert data["last_name"] == "Doe"
    assert "rol_id" in data

def test_create_user_input_from_dict():
    """Test creación desde dict"""
    data = {
        "first_name": "Jane",
        "last_name": "Smith",
        "documentation_id": "54321",
        "phone": "+654321",
        "email": "jane@example.com",
        "password": "hashed",
        "rol_id": uuid4()
    }
    
    input = CreateUserInput.from_dict(data)
    
    assert input.first_name == "Jane"
    assert input.email == "jane@example.com"
```

## Ventajas

✅ **Nomenclatura clara**: Sufijo `Input` identifica propósito
✅ **Conversión estándar**: `to_dict()` y `from_dict()` en todos
✅ **Type-safe**: Dataclasses con type hints
✅ **Simple**: Sin lógica compleja, solo estructura
✅ **Interoperable**: Fácil conversión con entidades
✅ **Testeable**: Fácil crear y verificar

## Consideraciones

### ⚠️ Sin Validación Compleja
Los inputs NO deben tener validación compleja. Son solo estructuras de datos:

```python
# ✅ BIEN - Solo estructura
@dataclass
class CreateUserInput(BaseInput):
    email: str
    password: str

# ❌ MAL - Validación en Input
@dataclass
class CreateUserInput(BaseInput):
    email: str
    
    def __post_init__(self):
        if "@" not in self.email:
            raise ValueError("Invalid email")
```

La validación se hace en:
- **Capa de aplicación**: Validación de formato (Pydantic DTOs)
- **Capa de servicios**: Reglas de negocio

### ⚠️ Conversión de UUIDs
Al convertir a dict, los UUIDs se mantienen como objetos UUID:

```python
data = input.to_dict()
# data["rol_id"] es UUID object, no string

# Si necesitas strings para serialización:
data = input.to_dict()
data["rol_id"] = str(data["rol_id"])
```

### ⚠️ Campos Opcionales en Update
Usar `None` para indicar "no actualizar":

```python
input = UpdateUserInput(
    first_name="New Name",
    email=None  # No actualizar email
)

# En el servicio, solo aplicar campos no-None
for key, value in input_data.items():
    if value is not None:
        user_data[key] = value
```

## Resumen

- **Sufijo `Input`**: Nomenclatura estándar
- **BaseInput**: Clase base con `to_dict()` y `from_dict()`
- **Dataclasses**: Estructura simple y clara
- **Create**: Campos requeridos
- **Update**: Campos opcionales
- **Conversión**: Fácil interoperabilidad con entidades
- **Sin validación**: Solo estructura de datos
- **Uso en servicios**: Convertir a dict para crear entidades
