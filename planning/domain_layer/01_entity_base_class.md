# Entity - Clase Base para Entidades

## Definición

`Entity` es la clase base abstracta que todas las entidades del dominio deben heredar. Proporciona métodos comunes de serialización y deserialización.

```python
# domain/entities/entity.py

from abc import ABC, abstractmethod
from typing import TypeVar, Dict, Any

T = TypeVar('T', bound='Entity')

class Entity(ABC):
    """
    Clase base abstracta para todas las entidades del dominio
    
    Proporciona métodos estándar de serialización/deserialización
    que todas las entidades deben implementar.
    """
    
    @classmethod
    @abstractmethod
    def from_dict(cls: type[T], data: Dict[str, Any]) -> T:
        """
        Crea una instancia de la entidad a partir de un diccionario
        
        Este método debe manejar la conversión de tipos cuando sea necesario
        (ej: string a UUID, string a int, etc.)
        
        Args:
            data: Diccionario con los datos de la entidad
            
        Returns:
            Instancia de la entidad
            
        Example:
            user_data = {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "email": "user@example.com",
                "age": 25
            }
            user = User.from_dict(user_data)
        """
        pass
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte la entidad a un diccionario
        
        Este método debe convertir tipos complejos a tipos serializables
        (ej: UUID a string, datetime a timestamp, etc.)
        
        Returns:
            Diccionario con los datos de la entidad
            
        Example:
            user = User(id=uuid_obj, email="user@example.com", age=25)
            user_dict = user.to_dict()
            # {
            #     "id": "550e8400-e29b-41d4-a716-446655440000",
            #     "email": "user@example.com",
            #     "age": 25
            # }
        """
        pass
```

## Propósito

La clase `Entity` sirve para:

1. **Estandarización**: Todas las entidades tienen la misma interfaz de serialización
2. **Conversión de tipos**: Facilita mapeo desde/hacia base de datos
3. **Serialización JSON**: Útil para APIs REST
4. **Testing**: Fácil crear instancias desde diccionarios
5. **Type safety**: Garantiza que todas las entidades implementen estos métodos

## Implementación en Entidades

Todas las entidades en `models/` deben heredar de `Entity` e implementar los métodos abstractos.

### Ejemplo: User

```python
# models/user.py

from dataclasses import dataclass, asdict
from uuid import UUID
from typing import Dict, Any
from domain.entities.entity import Entity

@dataclass
class User(Entity):
    """
    Entidad de dominio User
    
    Dataclass puro sin validación
    Solo tipos primitivos: str, int, float, bool, UUID
    """
    first_name: str
    last_name: str
    documentation_id: str
    phone: str
    email: str
    password: str
    rol_id: UUID
    created_by: UUID
    updated_by: UUID
    id: UUID
    created_at: int
    updated_at: int
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'User':
        """
        Crea User desde diccionario
        
        Maneja conversión de strings a UUIDs
        """
        return cls(
            id=UUID(data['id']) if isinstance(data['id'], str) else data['id'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            documentation_id=data['documentation_id'],
            phone=data['phone'],
            email=data['email'],
            password=data['password'],
            rol_id=UUID(data['rol_id']) if isinstance(data['rol_id'], str) else data['rol_id'],
            created_by=UUID(data['created_by']) if isinstance(data['created_by'], str) else data['created_by'],
            updated_by=UUID(data['updated_by']) if isinstance(data['updated_by'], str) else data['updated_by'],
            created_at=int(data['created_at']),
            updated_at=int(data['updated_at'])
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte User a diccionario
        
        Convierte UUIDs a strings para serialización
        """
        data = asdict(self)
        # Convertir UUIDs a strings
        data['id'] = str(data['id'])
        data['rol_id'] = str(data['rol_id'])
        data['created_by'] = str(data['created_by'])
        data['updated_by'] = str(data['updated_by'])
        return data
```

### Ejemplo: Classroom

```python
# models/classroom.py

from dataclasses import dataclass, asdict
from uuid import UUID
from typing import Dict, Any, Optional
from domain.entities.entity import Entity
from models.enums import ClassroomStatus

@dataclass
class Classroom(Entity):
    """Entidad de dominio Classroom"""
    name: str
    description: str
    course_class_id: UUID
    teacher_id: UUID
    start_date: int
    end_date: int
    status: ClassroomStatus
    created_by: UUID
    updated_by: UUID
    id: UUID
    created_at: int
    updated_at: int
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Classroom':
        """Crea Classroom desde diccionario"""
        return cls(
            id=UUID(data['id']) if isinstance(data['id'], str) else data['id'],
            name=data['name'],
            description=data['description'],
            course_class_id=UUID(data['course_class_id']) if isinstance(data['course_class_id'], str) else data['course_class_id'],
            teacher_id=UUID(data['teacher_id']) if isinstance(data['teacher_id'], str) else data['teacher_id'],
            start_date=int(data['start_date']),
            end_date=int(data['end_date']),
            status=ClassroomStatus(data['status']) if isinstance(data['status'], str) else data['status'],
            created_by=UUID(data['created_by']) if isinstance(data['created_by'], str) else data['created_by'],
            updated_by=UUID(data['updated_by']) if isinstance(data['updated_by'], str) else data['updated_by'],
            created_at=int(data['created_at']),
            updated_at=int(data['updated_at'])
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convierte Classroom a diccionario"""
        data = asdict(self)
        # Convertir UUIDs a strings
        data['id'] = str(data['id'])
        data['course_class_id'] = str(data['course_class_id'])
        data['teacher_id'] = str(data['teacher_id'])
        data['created_by'] = str(data['created_by'])
        data['updated_by'] = str(data['updated_by'])
        # Convertir enum a string
        data['status'] = data['status'].value
        return data
```

## Patrones de Conversión

### UUIDs
```python
# from_dict: string -> UUID
id=UUID(data['id']) if isinstance(data['id'], str) else data['id']

# to_dict: UUID -> string
data['id'] = str(data['id'])
```

### Enums
```python
# from_dict: string -> Enum
status=ClassroomStatus(data['status']) if isinstance(data['status'], str) else data['status']

# to_dict: Enum -> string
data['status'] = data['status'].value
```

### Timestamps (ya son int)
```python
# from_dict: asegurar que sea int
created_at=int(data['created_at'])

# to_dict: ya es int, no necesita conversión
```

### Campos opcionales
```python
# from_dict: manejar None
deleted_at=int(data['deleted_at']) if data.get('deleted_at') is not None else None

# to_dict: None se mantiene
# (asdict maneja None automáticamente)
```

## Uso de asdict()

Para simplificar `to_dict()`, usamos `dataclasses.asdict()`:

```python
from dataclasses import asdict

def to_dict(self) -> Dict[str, Any]:
    # Convierte todos los campos a dict automáticamente
    data = asdict(self)
    
    # Solo necesitamos convertir tipos complejos
    data['id'] = str(data['id'])  # UUID -> str
    data['status'] = data['status'].value  # Enum -> str
    
    return data
```

## Ventajas

✅ **Estandarización**: Todas las entidades tienen la misma interfaz
✅ **Conversión automática**: Maneja tipos complejos (UUID, Enum)
✅ **Serialización JSON**: Fácil convertir a JSON para APIs
✅ **Mapeo de BD**: Útil para convertir desde/hacia modelos SQLAlchemy
✅ **Testing**: Crear entidades desde dicts es trivial
✅ **Type hints**: Métodos tienen tipos claros

## Casos de Uso

### 1. Crear entidad desde datos de BD
```python
# Datos que vienen de la base de datos
db_row = {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    # ... otros campos
}

user = User.from_dict(db_row)
```

### 2. Serializar para API REST
```python
user = User(id=uuid_obj, email="user@example.com", ...)
response_data = user.to_dict()

# Retornar en FastAPI
return JSONResponse(content=response_data)
```

### 3. Testing
```python
def test_user_creation():
    user_data = {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "email": "test@example.com",
        # ... otros campos
    }
    user = User.from_dict(user_data)
    assert user.email == "test@example.com"
```

### 4. Mapeo desde SQLAlchemy
```python
# En el repositorio
def _to_entity(self, model: UserTable) -> User:
    # Convertir modelo SQLAlchemy a dict
    data = {
        "id": model.id,
        "email": model.email,
        # ... otros campos
    }
    # Usar from_dict para crear entidad
    return User.from_dict(data)
```

## Consideraciones

### ⚠️ Sin Validación
Las entidades NO validan datos en `from_dict()`. La validación debe hacerse en:
- Capa de aplicación (Pydantic schemas)
- Capa de infraestructura (constraints de BD)

### ⚠️ Conversión de Tipos
`from_dict()` debe ser defensivo y manejar diferentes tipos de entrada:
```python
# Bueno: maneja str y UUID
id=UUID(data['id']) if isinstance(data['id'], str) else data['id']

# Malo: asume que siempre es str
id=UUID(data['id'])  # Falla si ya es UUID
```

### ⚠️ Campos Opcionales
Manejar campos que pueden ser `None`:
```python
deleted_at=int(data['deleted_at']) if data.get('deleted_at') is not None else None
```

## Resumen

- **Clase base**: `Entity` con métodos abstractos
- **Implementación**: Todas las entidades heredan de `Entity`
- **Métodos**: `from_dict()` y `to_dict()`
- **Propósito**: Serialización/deserialización estándar
- **Sin validación**: Entidades son dataclasses puros
- **Tipos primitivos**: str, int, float, bool, UUID, Enum
