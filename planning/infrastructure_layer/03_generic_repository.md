# SQLAlchemyRepository - Repositorio Genérico

## Definición

`SQLAlchemyRepository[T, M]` es la **única** implementación de `Repository[T]` usando SQLAlchemy. Es completamente genérica y funciona para **cualquier** entidad sin necesidad de crear subclases específicas.

```python
# infrastructure/repositories/sqlalchemy/sqlalchemy_repository.py

from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy import select, func, delete as sql_delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError
from domain.repositories.repository import Repository
from domain.entities.entity import Entity
from domain.query import QueryFilter
from domain.exceptions import EntityNotFoundError, DuplicateEntityError, ValidationError
from infrastructure.repositories.sqlalchemy.query_parser import SQLAlchemyQueryParser

T = TypeVar('T', bound=Entity)
M = TypeVar('M')  # SQLAlchemy Table

class SQLAlchemyRepository(Repository[T], Generic[T, M]):
    """
    Implementación genérica de Repository usando SQLAlchemy
    
    Funciona para CUALQUIER entidad sin necesidad de subclases específicas.
    Usa from_dict() y to_dict() para mapeo Entity ↔ Table.
    
    Type parameters:
        T: Entidad de dominio (User, Classroom, etc.)
        M: Modelo SQLAlchemy (UserTable, ClassroomTable, etc.)
    
    Example:
        # Crear repositorio de User
        user_repo = SQLAlchemyRepository[User, UserTable](
            session=session,
            entity_class=User,
            table_class=UserTable
        )
        
        # Usar como cualquier Repository[User]
        users = await user_repo.read(query)
    """
    
    def __init__(
        self, 
        session: AsyncSession, 
        entity_class: Type[T],
        table_class: Type[M]
    ):
        """
        Args:
            session: Sesión async de SQLAlchemy
            entity_class: Clase de la entidad (ej: User)
            table_class: Clase del modelo SQLAlchemy (ej: UserTable)
        """
        self.session = session
        self.entity_class = entity_class
        self.table_class = table_class
        self.parser = SQLAlchemyQueryParser()
    
    async def create(self, entity: T) -> T:
        """
        Crea una nueva entidad en la base de datos
        
        Proceso:
        1. Convierte entidad a dict con to_dict()
        2. Crea modelo SQLAlchemy desde dict
        3. Inserta en BD
        4. Convierte modelo a entidad con from_dict()
        """
        try:
            # Convertir entidad a dict
            entity_dict = entity.to_dict()
            
            # Crear modelo SQLAlchemy
            model = self.table_class(**entity_dict)
            
            # Agregar a sesión y commit
            self.session.add(model)
            await self.session.commit()
            await self.session.refresh(model)
            
            # Convertir modelo a dict
            model_dict = {
                c.name: getattr(model, c.name) 
                for c in model.__table__.columns
            }
            
            # Crear entidad desde dict
            return self.entity_class.from_dict(model_dict)
            
        except IntegrityError as e:
            await self.session.rollback()
            
            # Detectar violación de constraints únicos
            error_msg = str(e).lower()
            if "unique" in error_msg or "duplicate" in error_msg:
                # Intentar extraer el campo del error
                field = "unknown"
                if "email" in error_msg:
                    field = "email"
                elif "documentation_id" in error_msg:
                    field = "documentation_id"
                
                raise DuplicateEntityError(
                    self.entity_class.__name__,
                    field,
                    "unknown"
                )
            
            raise ValidationError(f"Database integrity error: {str(e)}")
            
        except Exception as e:
            await self.session.rollback()
            raise ValidationError(f"Failed to create entity: {str(e)}")
    
    async def read(self, query: QueryFilter) -> List[T]:
        """
        Lee entidades que cumplan con el filtro
        
        SIEMPRE retorna una lista (puede estar vacía)
        
        Proceso:
        1. Construye query SQLAlchemy con parser
        2. Ejecuta query
        3. Convierte cada modelo a entidad con from_dict()
        """
        # Construir query SQLAlchemy
        stmt = self.parser.build_query(self.table_class, query)
        
        # Ejecutar query
        result = await self.session.execute(stmt)
        models = result.scalars().all()
        
        # Convertir cada modelo a entidad
        entities = []
        for model in models:
            # Convertir modelo a dict
            model_dict = {
                c.name: getattr(model, c.name) 
                for c in model.__table__.columns
            }
            
            # Crear entidad desde dict
            entity = self.entity_class.from_dict(model_dict)
            entities.append(entity)
        
        return entities
    
    async def update(self, query: QueryFilter, entity: T) -> T:
        """
        Actualiza UNA entidad que cumpla con el filtro
        
        Proceso:
        1. Busca la entidad con el filtro
        2. Actualiza campos del modelo con datos de la entidad
        3. Commit
        4. Convierte modelo actualizado a entidad
        """
        # Buscar la entidad
        stmt = self.parser.build_query(self.table_class, query)
        result = await self.session.execute(stmt)
        model = result.scalar_one_or_none()
        
        if model is None:
            raise EntityNotFoundError(self.entity_class.__name__)
        
        try:
            # Convertir entidad a dict
            entity_dict = entity.to_dict()
            
            # Actualizar campos del modelo
            for key, value in entity_dict.items():
                if hasattr(model, key):
                    setattr(model, key, value)
            
            # Commit
            await self.session.commit()
            await self.session.refresh(model)
            
            # Convertir modelo actualizado a entidad
            model_dict = {
                c.name: getattr(model, c.name) 
                for c in model.__table__.columns
            }
            return self.entity_class.from_dict(model_dict)
            
        except IntegrityError as e:
            await self.session.rollback()
            raise ValidationError(f"Database integrity error: {str(e)}")
            
        except Exception as e:
            await self.session.rollback()
            raise ValidationError(f"Failed to update entity: {str(e)}")
    
    async def delete(self, query: QueryFilter) -> int:
        """
        Elimina entidades que cumplan con el filtro
        
        Retorna el número de entidades eliminadas
        """
        # Construir DELETE statement
        stmt = sql_delete(self.table_class)
        
        # Aplicar filtros
        if query.conditions:
            where_clause = self.parser._build_where_clause(
                self.table_class,
                query.conditions,
                query.logical_operator
            )
            stmt = stmt.where(where_clause)
        
        # Ejecutar
        result = await self.session.execute(stmt)
        await self.session.commit()
        
        return result.rowcount
    
    async def count(self, query: Optional[QueryFilter] = None) -> int:
        """
        Cuenta entidades que cumplan con el filtro
        
        Si query es None, cuenta todas las entidades
        """
        # Construir COUNT statement
        stmt = select(func.count()).select_from(self.table_class)
        
        # Aplicar filtros si existen
        if query and query.conditions:
            where_clause = self.parser._build_where_clause(
                self.table_class,
                query.conditions,
                query.logical_operator
            )
            stmt = stmt.where(where_clause)
        
        # Ejecutar
        result = await self.session.execute(stmt)
        return result.scalar()
```

## Uso del Repositorio

### Crear Instancia

```python
from infrastructure.repositories.sqlalchemy.sqlalchemy_repository import SQLAlchemyRepository
from infrastructure.orm.user_model import UserTable
from models.user import User
from sqlalchemy.ext.asyncio import AsyncSession

# Crear repositorio de User
user_repo = SQLAlchemyRepository[User, UserTable](
    session=session,
    entity_class=User,
    table_class=UserTable
)

# Crear repositorio de Classroom
classroom_repo = SQLAlchemyRepository[Classroom, ClassroomTable](
    session=session,
    entity_class=Classroom,
    table_class=ClassroomTable
)
```

### Dependency Injection en FastAPI

```python
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from domain.repositories.repository import Repository
from models.user import User

def get_user_repository(
    session: AsyncSession = Depends(get_db)
) -> Repository[User]:
    """Dependency que retorna repositorio de User"""
    return SQLAlchemyRepository(session, User, UserTable)

@app.get("/users/{user_id}")
async def get_user(
    user_id: UUID,
    repo: Repository[User] = Depends(get_user_repository)
):
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    
    users = await repo.read(query)
    
    if not users:
        raise HTTPException(status_code=404, detail="User not found")
    
    return users[0].to_dict()
```

## Mapeo Entity ↔ Table

### Entity → Table (create/update)

```python
# En create() y update()

# 1. Entidad a dict
entity_dict = entity.to_dict()
# {"id": "550e8400-...", "email": "user@example.com", ...}

# 2. Dict a modelo
model = UserTable(**entity_dict)
# UserTable(id=UUID('550e8400-...'), email='user@example.com', ...)
```

### Table → Entity (read)

```python
# En read()

# 1. Modelo a dict
model_dict = {
    c.name: getattr(model, c.name) 
    for c in model.__table__.columns
}
# {"id": UUID('550e8400-...'), "email": "user@example.com", ...}

# 2. Dict a entidad
entity = User.from_dict(model_dict)
# User(id=UUID('550e8400-...'), email='user@example.com', ...)
```

## Manejo de Excepciones

### DuplicateEntityError

```python
try:
    user = await repo.create(new_user)
except DuplicateEntityError as e:
    # e.message = "User with email='user@example.com' already exists"
    print(f"Error: {e.message}")
```

### EntityNotFoundError

```python
try:
    user = await repo.update(query, updated_user)
except EntityNotFoundError as e:
    # e.message = "User not found"
    print(f"Error: {e.message}")
```

### ValidationError

```python
try:
    user = await repo.create(invalid_user)
except ValidationError as e:
    # e.message = "Failed to create entity: ..."
    print(f"Error: {e.message}")
```

## Ventajas del Repositorio Genérico

✅ **Un solo repositorio**: No necesitas crear `UserRepository`, `ClassroomRepository`, etc.
✅ **Reutilizable**: Funciona para cualquier entidad
✅ **Mantenible**: Cambios en un solo lugar
✅ **Type-safe**: Genéricos garantizan tipos correctos
✅ **Consistente**: Mismo comportamiento para todas las entidades
✅ **Testeable**: Fácil mockear

## Ejemplo Completo

```python
from uuid import uuid4
import time

# Crear sesión
async with AsyncSessionLocal() as session:
    # Crear repositorio
    user_repo = SQLAlchemyRepository[User, UserTable](
        session=session,
        entity_class=User,
        table_class=UserTable
    )
    
    # CREATE
    new_user = User(
        id=uuid4(),
        first_name="John",
        last_name="Doe",
        email="john@example.com",
        # ... otros campos
        created_at=int(time.time()),
        updated_at=int(time.time())
    )
    
    try:
        created_user = await user_repo.create(new_user)
        print(f"Usuario creado: {created_user.id}")
    except DuplicateEntityError:
        print("Email ya existe")
    
    # READ
    query = QueryFilter()
    query.add_condition("email", Operator.EQ, FieldKind.STRING, value="john@example.com")
    
    users = await user_repo.read(query)
    if users:
        user = users[0]
        print(f"Usuario encontrado: {user.email}")
    
    # UPDATE
    if users:
        user = users[0]
        user.first_name = "Jane"
        user.updated_at = int(time.time())
        
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user.id)
        
        updated_user = await user_repo.update(query, user)
        print(f"Usuario actualizado: {updated_user.first_name}")
    
    # DELETE
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user.id)
    
    deleted_count = await user_repo.delete(query)
    print(f"Eliminados: {deleted_count}")
    
    # COUNT
    total = await user_repo.count()
    print(f"Total usuarios: {total}")
```

## Testing

### Unit Test con Mock

```python
import pytest
from unittest.mock import AsyncMock, MagicMock

@pytest.mark.asyncio
async def test_create_user():
    # Mock session
    mock_session = AsyncMock(spec=AsyncSession)
    
    # Crear repositorio
    repo = SQLAlchemyRepository(mock_session, User, UserTable)
    
    # Mock del comportamiento
    new_user = User(id=uuid4(), email="test@example.com", ...)
    
    # Test
    result = await repo.create(new_user)
    
    # Verificar
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()
```

### Integration Test

```python
@pytest.mark.asyncio
async def test_create_and_read_user(async_session):
    """Test con BD real"""
    repo = SQLAlchemyRepository(async_session, User, UserTable)
    
    # Crear
    new_user = User(
        id=uuid4(),
        email="integration@test.com",
        # ... otros campos
    )
    created_user = await repo.create(new_user)
    
    # Leer
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=created_user.id)
    
    users = await repo.read(query)
    
    assert len(users) == 1
    assert users[0].email == "integration@test.com"
```

## Consideraciones

### ⚠️ Sesiones
Cada request debe tener su propia sesión:

```python
# ✅ Correcto - nueva sesión por request
async with AsyncSessionLocal() as session:
    repo = SQLAlchemyRepository(session, User, UserTable)
    # ... usar repo

# ❌ Incorrecto - reusar sesión entre requests
global_session = AsyncSessionLocal()  # NO hacer esto
```

### ⚠️ Rollback Automático
El repositorio hace rollback automáticamente en caso de error.

### ⚠️ Refresh después de Commit
Después de commit, se hace `refresh()` para obtener valores generados por la BD.

## Resumen

- **Único repositorio**: `SQLAlchemyRepository[T, M]`
- **Genérico**: Funciona para cualquier entidad
- **Mapeo**: Via `from_dict()` y `to_dict()`
- **Excepciones**: Maneja y convierte errores de BD
- **Async**: Totalmente asíncrono
- **Type-safe**: Genéricos de Python
