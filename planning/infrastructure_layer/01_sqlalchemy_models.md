# SQLAlchemy Models - Modelos ORM

## Definición

Los modelos SQLAlchemy son clases que mapean directamente a las tablas de PostgreSQL. Cada modelo representa una tabla y define sus columnas, tipos de datos y constraints.

## Base Declarativa

```python
# infrastructure/orm/base.py

from sqlalchemy.orm import DeclarativeBase

class Base(DeclarativeBase):
    """
    Clase base para todos los modelos SQLAlchemy
    
    Todos los modelos deben heredar de esta clase
    """
    pass
```

## Estructura de un Modelo

```python
# infrastructure/orm/user_table.py

from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base

class UserTable(Base):
    """
    Modelo SQLAlchemy para la tabla 'user'
    
    Mapea 1:1 con la tabla definida en el SQL schema
    """
    __tablename__ = "user"
    
    # Primary Key
    id = Column(UUID(as_uuid=True), primary_key=True)
    
    # Campos de negocio
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    documentation_id = Column(String, unique=True, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    
    # Foreign Keys
    rol_id = Column(UUID(as_uuid=True), ForeignKey("rol.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=False)
    
    # Timestamps (como integers - epoch time)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
```

## Características de los Modelos

### 1. Nomenclatura
- **Sufijo `Table`**: Todos los modelos terminan en `Table`
- **CamelCase**: Nombres en CamelCase (ej: `UserTable`, `ClassroomTable`)
- **Tabla en snake_case**: `__tablename__` en snake_case (ej: `"user"`, `"classroom"`)

### 2. Sin Relaciones
Los modelos **NO** definen relaciones (`relationship()`):

```python
# ❌ NO hacer esto
class UserTable(Base):
    __tablename__ = "user"
    
    rol = relationship("RolTable", back_populates="users")  # NO

# ✅ Solo foreign keys
class UserTable(Base):
    __tablename__ = "user"
    
    rol_id = Column(UUID(as_uuid=True), ForeignKey("rol.id"))  # SÍ
```

**Razón**: Mantenemos los modelos simples. Las relaciones se manejan en la capa de aplicación.

### 3. Timestamps como Integers
Los campos de fecha/hora se almacenan como integers (epoch time):

```python
created_at = Column(Integer, nullable=False)
updated_at = Column(Integer, nullable=False)
```

**NO** usamos defaults automáticos en SQLAlchemy:
```python
# ❌ NO hacer esto
created_at = Column(Integer, default=lambda: int(time.time()))

# ✅ La entidad maneja los timestamps
created_at = Column(Integer, nullable=False)
```

### 4. UUIDs
Usamos el tipo `UUID` de PostgreSQL:

```python
from sqlalchemy.dialects.postgresql import UUID

id = Column(UUID(as_uuid=True), primary_key=True)
```

`as_uuid=True` hace que SQLAlchemy convierta automáticamente entre `UUID` de Python y `UUID` de PostgreSQL.

### 5. Constraints
Definimos constraints directamente en las columnas:

```python
# Unique constraint
email = Column(String, unique=True, nullable=False)

# Foreign key
rol_id = Column(UUID(as_uuid=True), ForeignKey("rol.id"), nullable=False)

# Not null
first_name = Column(String, nullable=False)
```

## Ejemplos de Modelos

### UserTable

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
    documentation_id = Column(String, unique=True, nullable=False)
    phone = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    rol_id = Column(UUID(as_uuid=True), ForeignKey("rol.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
```

### ClassroomTable

```python
# infrastructure/orm/classroom_table.py

from sqlalchemy import Column, String, Integer, ForeignKey, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base
from models.enums import ClassroomStatus

class ClassroomTable(Base):
    __tablename__ = "classroom"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    course_class_id = Column(UUID(as_uuid=True), ForeignKey("course_class.id"), nullable=False)
    teacher_id = Column(UUID(as_uuid=True), ForeignKey("user.id"), nullable=False)
    start_date = Column(Integer, nullable=False)
    end_date = Column(Integer, nullable=False)
    status = Column(SQLEnum(ClassroomStatus), nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
```

### RolTable

```python
# infrastructure/orm/rol_table.py

from sqlalchemy import Column, String, Integer
from sqlalchemy.dialects.postgresql import UUID
from infrastructure.orm.base import Base

class RolTable(Base):
    __tablename__ = "rol"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=False)
    created_by = Column(UUID(as_uuid=True), nullable=False)
    updated_by = Column(UUID(as_uuid=True), nullable=False)
    created_at = Column(Integer, nullable=False)
    updated_at = Column(Integer, nullable=False)
```

## Mapeo de Tipos SQL → SQLAlchemy

| SQL Type | SQLAlchemy Type | Import |
|----------|----------------|--------|
| `UUID` | `UUID(as_uuid=True)` | `from sqlalchemy.dialects.postgresql import UUID` |
| `VARCHAR` | `String` | `from sqlalchemy import String` |
| `INTEGER` | `Integer` | `from sqlalchemy import Integer` |
| `ENUM` | `Enum(PythonEnum)` | `from sqlalchemy import Enum` |
| `BOOLEAN` | `Boolean` | `from sqlalchemy import Boolean` |

## Conversión Table ↔ Entity

El repositorio usa `from_dict()` y `to_dict()` para convertir:

### Table → Entity

```python
# En el repositorio
def _model_to_entity(self, model: UserTable) -> User:
    """Convierte modelo SQLAlchemy a entidad de dominio"""
    # Convertir modelo a dict
    model_dict = {
        c.name: getattr(model, c.name) 
        for c in model.__table__.columns
    }
    
    # Usar from_dict() de la entidad
    return User.from_dict(model_dict)
```

### Entity → Table

```python
# En el repositorio
def _entity_to_model(self, entity: User) -> UserTable:
    """Convierte entidad de dominio a modelo SQLAlchemy"""
    # Usar to_dict() de la entidad
    entity_dict = entity.to_dict()
    
    # Crear modelo desde dict
    return UserTable(**entity_dict)
```

## Creación de Tablas

### Con create_all()

```python
# Para desarrollo/testing
from infrastructure.orm.base import Base
from infrastructure.database.engine import async_engine

async def create_tables():
    """Crea todas las tablas en la BD"""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
```

### Con Alembic (Producción)

```bash
# Inicializar Alembic
alembic init alembic

# Crear migración
alembic revision --autogenerate -m "Initial migration"

# Aplicar migración
alembic upgrade head
```

## Índices

Para mejorar performance, agregar índices en campos frecuentemente consultados:

```python
from sqlalchemy import Index

class UserTable(Base):
    __tablename__ = "user"
    
    id = Column(UUID(as_uuid=True), primary_key=True)
    email = Column(String, unique=True, nullable=False, index=True)  # Índice
    documentation_id = Column(String, unique=True, nullable=False, index=True)
    
    # O definir índices compuestos
    __table_args__ = (
        Index('idx_user_email_status', 'email', 'status'),
    )
```

## Ventajas

✅ **Mapeo directo**: 1:1 con tablas SQL
✅ **Simple**: Sin relaciones complejas
✅ **Type-safe**: SQLAlchemy valida tipos
✅ **Portable**: Fácil cambiar de BD
✅ **Mantenible**: Estructura clara y consistente

## Consideraciones

### ⚠️ Sin Defaults Automáticos
Los timestamps NO se generan automáticamente en SQLAlchemy. La entidad debe proporcionarlos:

```python
# En la aplicación
user = User(
    id=uuid4(),
    email="user@example.com",
    created_at=int(time.time()),  # La app proporciona esto
    updated_at=int(time.time())
)
```

### ⚠️ Enums
Los enums deben importarse desde `models.enums`:

```python
from models.enums import ClassroomStatus
from sqlalchemy import Enum as SQLEnum

status = Column(SQLEnum(ClassroomStatus), nullable=False)
```

### ⚠️ Nombres de Tablas
Deben coincidir exactamente con los nombres en el SQL schema:

```python
__tablename__ = "user"  # No "users" ni "User"
```

## Resumen

- **Nomenclatura**: `UserTable`, `ClassroomTable`, etc.
- **Sin relaciones**: Solo foreign keys
- **Timestamps**: Integers, sin defaults
- **UUIDs**: `UUID(as_uuid=True)`
- **Mapeo**: Via `from_dict()` y `to_dict()`
- **Creación**: `create_all()` o Alembic
