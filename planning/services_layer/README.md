# Services Layer - Capa de Servicios

## Descripción

La **Services Layer** (Capa de Servicios) contiene la **lógica de negocio** de la aplicación. Los servicios orquestan el uso de repositorios, implementan reglas de negocio, y proporcionan una API limpia para que la capa de aplicación (FastAPI) consuma.

## Ubicación en la Arquitectura

```
┌─────────────────────────────────────────┐
│    Application Layer (FastAPI)          │
│    - Endpoints REST                      │
│    - DTOs (Pydantic)                     │
│    - Exception handlers                  │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│    Services Layer  ⭐                    │
│    - Lógica de negocio                   │
│    - Orquestación de repositorios        │
│    - Validaciones de negocio             │
│    - Manejo de errores (ServiceError)    │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│    Domain Layer                          │
│    - Entities                            │
│    - Repository interfaces               │
│    - Query objects                       │
└─────────────────┬───────────────────────┘
                  │
                  ↓
┌─────────────────────────────────────────┐
│    Infrastructure Layer                  │
│    - Repository implementations          │
│    - Database connection                 │
└─────────────────────────────────────────┘
```

## Índice de Documentación

### [01. Error Handling](01_error_handling.md)
**Manejo de Errores**

Documenta el sistema de errores de la capa de servicios:
- Clase `ServiceError` única
- Mensajes estáticos para i18n
- Catálogo de errores predefinidos en `services/errors.py`
- Estructura: `code`, `message`, `extensions`
- Conversión de excepciones de dominio a `ServiceError`

**Puntos clave:**
- ✅ Un solo tipo de excepción: `ServiceError`
- ✅ Mensajes sin interpolación (traducibles)
- ✅ Data dinámica en `extensions`
- ✅ Errores predefinidos como funciones

---

### [02. Input Objects](02_input_objects.md)
**Objetos de Entrada**

Define los objetos estructurados para operaciones de escritura:
- Sufijo `Input` en nomenclatura
- Clase base `BaseInput` con `to_dict()` y `from_dict()`
- Patrones: Create (campos requeridos), Update (campos opcionales)
- Conversión flexible entre Input, Dict y Entity

**Puntos clave:**
- ✅ Sufijo `Input` obligatorio
- ✅ Métodos `to_dict()` y `from_dict()`
- ✅ Dataclasses simples sin validación compleja
- ✅ Interoperabilidad con entidades

---

### [03. Service Structure](03_service_structure.md)
**Estructura de Servicios**

Documenta la organización y patrones de los servicios:
- Un servicio por entidad (o transversal)
- Métodos de lectura usan `QueryFilter`, retornan `List[Entity]`
- Métodos de escritura usan `Input` objects, lanzan `ServiceError`
- Orquestación de múltiples repositorios
- Helpers privados con prefijo `_`
- Reglas de negocio y validaciones

**Puntos clave:**
- ✅ Lectura NO lanza excepciones (retorna lista vacía)
- ✅ Escritura SÍ lanza `ServiceError`
- ✅ Orquestación de múltiples repositorios
- ✅ Sin transacciones explícitas (por ahora)

---

### [04. Dependency Injection](04_dependency_injection.md)
**Inyección de Dependencias**

Define cómo se inyectan dependencias en los servicios:
- Constructor injection en servicios
- Factories en `config/services_factory.py`
- Integración con FastAPI via `Depends`
- Testing con mocks

**Puntos clave:**
- ✅ Factories en `config/services_factory.py`
- ✅ Constructor injection en servicios
- ✅ Una sesión de BD por request
- ✅ Testing sin factories (inyección directa)

---

## Estructura de Archivos

```
services/
├── __init__.py
├── exceptions.py              # ServiceError
├── errors.py                  # Catálogo de errores predefinidos
├── inputs/                    # Input objects
│   ├── __init__.py
│   ├── base.py                # BaseInput
│   ├── user_inputs.py         # CreateUserInput, UpdateUserInput, etc.
│   ├── classroom_inputs.py
│   ├── attendance_inputs.py
│   └── ...
├── user_service.py           # UserService
├── classroom_service.py      # ClassroomService
├── attendance_service.py     # AttendanceService
├── session_service.py        # SessionService
├── report_service.py         # ReportService (transversal)
└── ...

config/
└── services_factory.py       # Factory functions
```

## Principios de Diseño

### 1. Separación de Responsabilidades

```
DTOs (Pydantic)     → Validación de formato
    ↓
Inputs (dataclass)  → Estructura de datos
    ↓
Services            → Lógica de negocio
    ↓
Repositories        → Persistencia
```

### 2. Lógica de Negocio Centralizada

Toda la lógica de negocio está en los servicios:
- Validaciones de reglas de negocio
- Orquestación de múltiples repositorios
- Cálculos complejos
- Transformaciones de datos

### 3. Consistencia

Todos los servicios siguen el mismo patrón:
- Constructor injection
- Métodos de lectura con `QueryFilter`
- Métodos de escritura con `Input` objects
- Lanzan `ServiceError` para errores de negocio
- Helpers privados con prefijo `_`

### 4. Testabilidad

Los servicios son fáciles de testear:
- Dependencias inyectadas en constructor
- Fácil mockear repositorios
- Sin dependencias ocultas
- Lógica pura sin side effects

## Patrones de Uso

### Lectura

```python
# Múltiples registros
async def get_users(self, query: QueryFilter) -> List[User]:
    return await self.user_repo.read(query)

# Un registro (retorna lista)
async def get_user_by_id(self, user_id: UUID) -> List[User]:
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    return await self.user_repo.read(query)
```

### Escritura

```python
async def create_user(self, input: CreateUserInput) -> User:
    # 1. Validar reglas de negocio
    await self._verify_rol_exists(input.rol_id)
    await self._verify_email_unique(input.email)
    
    # 2. Convertir input a dict
    user_data = input.to_dict()
    user_data["id"] = uuid4()
    
    # 3. Crear entidad
    new_user = User.from_dict(user_data)
    
    # 4. Persistir
    return await self.user_repo.create(new_user)
```

### Manejo de Errores

```python
# Lanzar ServiceError
if not roles:
    raise ROL_NOT_FOUND(rol_id)

# Convertir excepciones de dominio
try:
    return await self.user_repo.create(new_user)
except DuplicateEntityError:
    raise USER_EMAIL_ALREADY_EXISTS(input.email)
```

## Ventajas de esta Arquitectura

✅ **Lógica centralizada**: Reglas de negocio en un solo lugar
✅ **Reutilizable**: Servicios usados por múltiples endpoints
✅ **Testeable**: Fácil mockear dependencias
✅ **Mantenible**: Estructura clara y consistente
✅ **Escalable**: Fácil agregar nuevos servicios
✅ **Type-safe**: Type hints en todo el flujo
✅ **Flexible**: Soporta servicios transversales
✅ **Traducible**: Errores con mensajes estáticos

## Flujo de Datos

```
1. Request → FastAPI Endpoint
   ↓
2. Endpoint recibe DTO (Pydantic)
   ↓
3. DTO → Input (dataclass)
   ↓
4. Endpoint inyecta Service (via Depends)
   ↓
5. Service ejecuta lógica de negocio
   ↓
6. Service usa Repositories
   ↓
7. Service retorna Entity
   ↓
8. Endpoint convierte Entity → Response DTO
   ↓
9. Response → Cliente
```

## Ejemplo Completo

```python
# services/user_service.py
class UserService:
    def __init__(self, user_repo: Repository[User], rol_repo: Repository[Rol]):
        self.user_repo = user_repo
        self.rol_repo = rol_repo
    
    async def create_user(self, input: CreateUserInput) -> User:
        await self._verify_rol_exists(input.rol_id)
        await self._verify_email_unique(input.email)
        
        user_data = input.to_dict()
        user_data["id"] = uuid4()
        new_user = User.from_dict(user_data)
        
        return await self.user_repo.create(new_user)

# config/services_factory.py
def create_user_service(session: AsyncSession) -> UserService:
    user_repo = SQLAlchemyRepository(session, User, UserTable)
    rol_repo = SQLAlchemyRepository(session, Rol, RolTable)
    return UserService(user_repo, rol_repo)

# application/dependencies.py
def get_user_service(session: AsyncSession = Depends(get_db)) -> UserService:
    return create_user_service(session)

# application/routers/users.py
@router.post("/users")
async def create_user(
    data: CreateUserDTO,
    service: UserService = Depends(get_user_service)
):
    input = CreateUserInput(**data.model_dump())
    user = await service.create_user(input)
    return user.to_dict()
```

## Consideraciones Importantes

### ⚠️ Lectura vs Escritura

- **Lectura**: NO lanza excepciones, retorna lista vacía
- **Escritura**: SÍ lanza `ServiceError` para validaciones

### ⚠️ Transacciones

Por ahora, **no se manejan transacciones explícitas**. Cada operación de repositorio es atómica.

### ⚠️ Servicios vs Repositorios

- **Repositorios**: Solo CRUD, sin lógica de negocio
- **Servicios**: Lógica de negocio, validaciones, orquestación

### ⚠️ Helpers Privados

Usar prefijo `_` para métodos internos que no deben ser llamados desde fuera del servicio.

## Próximos Pasos

Una vez implementada la capa de servicios:

1. Implementar servicios para cada entidad
2. Crear factories en `config/services_factory.py`
3. Integrar con FastAPI (Application Layer)
4. Agregar tests unitarios
5. Documentar reglas de negocio específicas

---

**Nota**: Esta documentación fue creada como parte del proceso de planning antes de la implementación del código.
