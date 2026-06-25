# Guía de Pruebas - Attendance Control Backend

Esta guía te ayudará a comenzar a probar las capas que hemos construido hasta ahora.

## 📋 Prerequisitos

1. PostgreSQL instalado y corriendo
2. Python 3.10 o superior
3. pip instalado

## 🚀 Setup Inicial

### 1. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 2. Configurar Variables de Entorno

El archivo `.env` ya está creado con valores por defecto. Ajusta según tu configuración:

```bash
# Edita .env si necesitas cambiar la configuración
nano .env
```

**Importante**: Asegúrate de que `DATABASE_URL` tenga las credenciales correctas de tu PostgreSQL.

### 3. Inicializar Base de Datos

```bash
# Opción 1: Usar el script automático
./scripts/init_db.sh

# Opción 2: Manual
psql -h localhost -U postgres -c "CREATE DATABASE attendance_db;"
psql -h localhost -U postgres -d attendance_db -f "attendance control final (2).sql"
```

## 🧪 Ejecutar Pruebas

### Prueba Rápida de Conexión

```bash
python scripts/test_connection.py
```

Este script verifica:
- ✓ Configuración cargada correctamente
- ✓ Conexión a base de datos
- ✓ Engine y Session Factory funcionando
- ✓ Repositorio básico funcionando

### Script de Pruebas Personalizado

Usa `scripts/quick_test.py` para tus propias pruebas:

```bash
python scripts/quick_test.py
```

Edita este archivo para agregar tus propias pruebas.

## 📝 Ejemplos de Uso

### Ejemplo 1: Probar un Repositorio

```python
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

async def test_user_repository():
    from config.settings import get_settings
    from infrastructure.database.engine import init_engine, dispose_engine
    from infrastructure.database.session import get_session_factory
    from config.services_factory import create_user_repository
    from domain.query.query_filter import QueryFilter
    from domain.query.operators import Operator
    from domain.query.field_kind import FieldKind
    
    settings = get_settings()
    await init_engine(settings.DATABASE_URL)
    session_factory = get_session_factory()
    
    async with session_factory() as session:
        user_repo = create_user_repository(session)
        
        # Buscar usuario por email
        query = QueryFilter()
        query.add_condition("email", Operator.EQ, FieldKind.STRING, value="test@example.com")
        users = await user_repo.read(query)
        
        print(f"Usuarios encontrados: {len(users)}")
    
    await dispose_engine()

asyncio.run(test_user_repository())
```

### Ejemplo 2: Crear un Registro

```python
import asyncio
import uuid
import time
from models.rol import Rol

async def test_create_rol():
    from config.settings import get_settings
    from infrastructure.database.engine import init_engine, dispose_engine
    from infrastructure.database.session import get_session_factory
    from config.services_factory import create_rol_repository
    
    settings = get_settings()
    await init_engine(settings.DATABASE_URL)
    session_factory = get_session_factory()
    
    async with session_factory() as session:
        rol_repo = create_rol_repository(session)
        
        # Crear nuevo rol
        new_rol = Rol(
            id=uuid.uuid4(),
            name="Test Role",
            created_at=int(time.time()),
            updated_at=int(time.time())
        )
        
        created_rol = await rol_repo.create(new_rol)
        print(f"Rol creado: {created_rol.name} (ID: {created_rol.id})")
    
    await dispose_engine()

asyncio.run(test_create_rol())
```

### Ejemplo 3: Usar QueryFilter Avanzado

```python
from domain.query.query_filter import QueryFilter
from domain.query.operators import Operator, LogicalOperator
from domain.query.field_kind import FieldKind

# Crear query con múltiples condiciones
query = QueryFilter()
query.add_condition("status", Operator.EQ, FieldKind.STRING, value="Active")
query.add_condition("created_at", Operator.GT, FieldKind.INTEGER, value=1704067200)
query.set_logical_operator(LogicalOperator.AND)
query.set_limit(10)
query.set_order("created_at", desc=True)

# Usar con repositorio
results = await repo.read(query)
```

## 🔧 Estructura de Pruebas

```
scripts/
├── init_db.sh           # Inicializa la base de datos
├── test_connection.py   # Prueba completa de conexión
└── quick_test.py        # Template para tus pruebas

tests/                   # (Crear cuando necesites tests formales)
└── ...
```

## 📚 Capas Disponibles para Probar

### ✅ Domain Layer
- `domain/entities/` - Entidad base
- `domain/query/` - QueryFilter, Operators, FieldKind
- `domain/repositories/` - Interfaz Repository[T]
- `domain/exceptions/` - Excepciones de dominio

### ✅ Models Layer
- `models/*.py` - Todos los modelos de dominio (User, Rol, Classroom, etc.)
- `models/enums.py` - Enums de estado

### ✅ Infrastructure Layer
- `infrastructure/orm/` - Tablas SQLAlchemy
- `infrastructure/database/` - Engine y Session management
- `infrastructure/repositories/sqlalchemy/` - Implementación de Repository

### ✅ Config Layer
- `config/settings.py` - Configuración con Pydantic
- `config/services_factory.py` - Factories para repositorios

### ✅ Services Layer
- `services/*/` - 13 servicios con firmas completas (métodos vacíos)

## 🎯 Próximos Pasos

1. **Probar conexión**: Ejecuta `python scripts/test_connection.py`
2. **Crear datos de prueba**: Inserta algunos registros en la BD
3. **Probar repositorios**: Usa `quick_test.py` para probar CRUD
4. **Implementar servicios**: Agrega lógica a los métodos de servicios según necesites
5. **Crear tests formales**: Usa pytest cuando estés listo

## ⚠️ Notas Importantes

- Los servicios tienen métodos vacíos (solo `pass`). Implementa la lógica según necesites.
- Usa `QueryFilter` para todas las búsquedas en repositorios.
- Todos los repositorios usan la interfaz genérica `Repository[T]`.
- Las sesiones se manejan con context managers (`async with`).
- Siempre llama a `dispose_engine()` al finalizar.

## 🐛 Troubleshooting

### Error: "database does not exist"
```bash
psql -h localhost -U postgres -c "CREATE DATABASE attendance_db;"
```

### Error: "relation does not exist"
```bash
psql -h localhost -U postgres -d attendance_db -f "attendance control final (2).sql"
```

### Error: "connection refused"
- Verifica que PostgreSQL esté corriendo
- Verifica las credenciales en `.env`

### Error de imports
```bash
# Asegúrate de estar en el directorio correcto
cd /home/ernie/projects/personal/attendance/attendance_backend
python scripts/quick_test.py
```
