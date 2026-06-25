# Service Structure - Estructura y Patrones de Servicios

## Definición

Los servicios son clases que contienen la **lógica de negocio** de la aplicación. Cada servicio puede estar asociado a una entidad principal o ser transversal, y orquesta el uso de uno o más repositorios para ejecutar operaciones complejas.

## Principios de Diseño

1. **Un servicio por entidad** (o transversal si no está asociado a entidad)
2. **Métodos de lectura usan QueryFilter**: Retornan listas (vacías si no hay resultados)
3. **Métodos de escritura usan Input objects**: Para operaciones estructuradas
4. **Lanza ServiceError**: Para errores de negocio
5. **Orquesta repositorios**: Puede usar múltiples repositorios
6. **Contiene reglas de negocio**: Validaciones y lógica compleja
7. **Sin transacciones explícitas**: Cada operación es atómica

## Estructura Base de un Servicio

```python
# services/user_service.py

from typing import List, Optional
from uuid import UUID, uuid4
import time
from domain.repositories.repository import Repository
from domain.query import QueryFilter, Operator, FieldKind
from domain.exceptions import DuplicateEntityError, EntityNotFoundError
from models.user import User
from models.rol import Rol
from services.exceptions import ServiceError
from services.errors import (
    USER_NOT_FOUND,
    USER_EMAIL_ALREADY_EXISTS,
    USER_DOCUMENTATION_ID_ALREADY_EXISTS,
    ROL_NOT_FOUND
)
from services.inputs.user_inputs import CreateUserInput, UpdateUserInput

class UserService:
    """
    Servicio que gestiona operaciones sobre User
    
    Responsabilidades:
    - Implementar reglas de negocio relacionadas a usuarios
    - Orquestar repositorios (user_repo, rol_repo)
    - Validar datos antes de persistir
    - Lanzar ServiceError en caso de violación de reglas
    
    Patrones:
    - Métodos de lectura reciben QueryFilter y retornan List[Entity]
    - Métodos de escritura reciben Input objects
    - Siempre lanza ServiceError (nunca excepciones de dominio)
    """
    
    def __init__(
        self,
        user_repo: Repository[User],
        rol_repo: Repository[Rol]
    ):
        """
        Inicializa el servicio con sus dependencias
        
        Args:
            user_repo: Repositorio de usuarios
            rol_repo: Repositorio de roles (para validaciones)
        """
        self.user_repo = user_repo
        self.rol_repo = rol_repo
    
    # ========== OPERACIONES DE LECTURA ==========
    
    async def get_users(self, query: QueryFilter) -> List[User]:
        """
        Obtiene usuarios según filtro
        
        Args:
            query: QueryFilter con condiciones, paginación, ordenamiento
            
        Returns:
            Lista de usuarios (vacía si no hay coincidencias)
            
        Example:
            query = QueryFilter()
            query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
            query.set_pagination(limit=50, offset=0)
            users = await service.get_users(query)
        """
        return await self.user_repo.read(query)
    
    async def get_user_by_id(self, user_id: UUID) -> List[User]:
        """
        Busca usuario por ID
        
        Args:
            user_id: ID del usuario
            
        Returns:
            Lista con el usuario (vacía si no existe)
            
        Note:
            Retorna lista para mantener consistencia.
            La capa de aplicación decide si lanzar 404.
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        return await self.user_repo.read(query)
    
    async def count_users(self, query: Optional[QueryFilter] = None) -> int:
        """
        Cuenta usuarios según filtro
        
        Args:
            query: QueryFilter opcional (None = contar todos)
            
        Returns:
            Número de usuarios
        """
        return await self.user_repo.count(query)
    
    # ========== OPERACIONES DE ESCRITURA ==========
    
    async def create_user(self, input: CreateUserInput) -> User:
        """
        Crea un nuevo usuario
        
        Reglas de negocio:
        - El rol debe existir
        - El email debe ser único
        - El documentation_id debe ser único
        
        Args:
            input: Datos para crear usuario
            
        Returns:
            Usuario creado
            
        Raises:
            ServiceError: Si viola alguna regla de negocio
        """
        # Regla: Verificar que el rol existe
        await self._verify_rol_exists(input.rol_id)
        
        # Regla: Verificar que el email no existe
        await self._verify_email_unique(input.email)
        
        # Regla: Verificar que el documentation_id no existe
        await self._verify_documentation_id_unique(input.documentation_id)
        
        # Convertir input a dict
        user_data = input.to_dict()
        
        # Agregar campos adicionales
        user_data.update({
            "id": uuid4(),
            "created_by": uuid4(),  # TODO: obtener del contexto de autenticación
            "updated_by": uuid4(),
            "created_at": int(time.time()),
            "updated_at": int(time.time())
        })
        
        # Crear entidad
        new_user = User.from_dict(user_data)
        
        # Persistir
        try:
            return await self.user_repo.create(new_user)
        except DuplicateEntityError:
            # Convertir excepción de dominio a ServiceError
            raise USER_EMAIL_ALREADY_EXISTS(input.email)
    
    async def update_user(self, user_id: UUID, input: UpdateUserInput) -> User:
        """
        Actualiza un usuario existente
        
        Reglas de negocio:
        - El usuario debe existir
        - Si cambia email, debe ser único
        
        Args:
            user_id: ID del usuario a actualizar
            input: Datos a actualizar (campos opcionales)
            
        Returns:
            Usuario actualizado
            
        Raises:
            ServiceError: Si viola alguna regla de negocio
        """
        # Obtener usuario actual
        users = await self.get_user_by_id(user_id)
        
        if not users:
            raise USER_NOT_FOUND(user_id)
        
        current_user = users[0]
        
        # Si cambia el email, verificar que sea único
        if input.email and input.email != current_user.email:
            await self._verify_email_unique(input.email)
        
        # Convertir usuario actual a dict
        user_data = current_user.to_dict()
        
        # Aplicar cambios del input (solo campos no-None)
        input_data = input.to_dict()
        for key, value in input_data.items():
            if value is not None:
                user_data[key] = value
        
        # Actualizar timestamps
        user_data["updated_at"] = int(time.time())
        user_data["updated_by"] = uuid4()  # TODO: contexto
        
        # Crear entidad actualizada
        updated_user = User.from_dict(user_data)
        
        # Persistir
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        try:
            return await self.user_repo.update(query, updated_user)
        except EntityNotFoundError:
            raise USER_NOT_FOUND(user_id)
    
    async def delete_user(self, user_id: UUID) -> bool:
        """
        Elimina un usuario
        
        Reglas de negocio:
        - El usuario debe existir
        
        Args:
            user_id: ID del usuario a eliminar
            
        Returns:
            True si se eliminó correctamente
            
        Raises:
            ServiceError: Si el usuario no existe
        """
        # Verificar que existe
        users = await self.get_user_by_id(user_id)
        
        if not users:
            raise USER_NOT_FOUND(user_id)
        
        # Eliminar
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        deleted_count = await self.user_repo.delete(query)
        return deleted_count > 0
    
    # ========== MÉTODOS PRIVADOS (HELPERS) ==========
    
    async def _verify_rol_exists(self, rol_id: UUID) -> None:
        """
        Verifica que un rol existe
        
        Raises:
            ServiceError: Con code ROL_NOT_FOUND si no existe
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=rol_id)
        
        roles = await self.rol_repo.read(query)
        
        if not roles:
            raise ROL_NOT_FOUND(rol_id)
    
    async def _verify_email_unique(self, email: str) -> None:
        """
        Verifica que un email no existe
        
        Raises:
            ServiceError: Con code USER_EMAIL_ALREADY_EXISTS si existe
        """
        query = QueryFilter()
        query.add_condition("email", Operator.EQ, FieldKind.STRING, value=email)
        
        existing_users = await self.user_repo.read(query)
        
        if existing_users:
            raise USER_EMAIL_ALREADY_EXISTS(email)
    
    async def _verify_documentation_id_unique(self, documentation_id: str) -> None:
        """
        Verifica que un documentation_id no existe
        
        Raises:
            ServiceError: Con code USER_DOCUMENTATION_ID_ALREADY_EXISTS si existe
        """
        query = QueryFilter()
        query.add_condition("documentation_id", Operator.EQ, FieldKind.STRING, value=documentation_id)
        
        existing_users = await self.user_repo.read(query)
        
        if existing_users:
            raise USER_DOCUMENTATION_ID_ALREADY_EXISTS(documentation_id)
```

## Organización de Métodos

### 1. Métodos de Lectura

**Patrón**: Reciben `QueryFilter` y **siempre retornan `List[Entity]`** (vacía si no hay resultados)

```python
# Lectura múltiple
async def get_users(self, query: QueryFilter) -> List[User]:
    """Retorna lista (vacía si no hay coincidencias)"""
    return await self.user_repo.read(query)

# Lectura por ID - TAMBIÉN retorna lista
async def get_user_by_id(self, user_id: UUID) -> List[User]:
    """Retorna lista con 1 elemento o lista vacía"""
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    return await self.user_repo.read(query)

# Conteo
async def count_users(self, query: Optional[QueryFilter] = None) -> int:
    """Retorna número de entidades"""
    return await self.user_repo.count(query)
```

**Importante**: Los métodos de lectura **NO lanzan excepciones** si no encuentran resultados. La capa de aplicación decide si retornar 404.

### 2. Métodos de Escritura

**Patrón**: Reciben `Input` objects, validan reglas de negocio, y **SÍ lanzan `ServiceError`**

```python
# Creación
async def create_user(self, input: CreateUserInput) -> User:
    """
    1. Validar reglas de negocio (lanza ServiceError si falla)
    2. Convertir input a dict
    3. Agregar campos adicionales
    4. Crear entidad
    5. Persistir
    """
    # Validaciones (lanzan ServiceError)
    await self._verify_rol_exists(input.rol_id)
    await self._verify_email_unique(input.email)
    
    # Crear y persistir
    user_data = input.to_dict()
    user_data["id"] = uuid4()
    new_user = User.from_dict(user_data)
    return await self.user_repo.create(new_user)

# Actualización
async def update_user(self, user_id: UUID, input: UpdateUserInput) -> User:
    """
    1. Verificar que existe (lanza ServiceError si no)
    2. Validar reglas de negocio
    3. Aplicar cambios
    4. Persistir
    """
    users = await self.get_user_by_id(user_id)
    
    if not users:
        raise USER_NOT_FOUND(user_id)  # Lanza ServiceError
    
    current_user = users[0]
    # Aplicar cambios y persistir...

# Eliminación
async def delete_user(self, user_id: UUID) -> bool:
    """
    1. Verificar que existe (lanza ServiceError si no)
    2. Eliminar
    """
    users = await self.get_user_by_id(user_id)
    
    if not users:
        raise USER_NOT_FOUND(user_id)  # Lanza ServiceError
    
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    deleted_count = await self.user_repo.delete(query)
    return deleted_count > 0
```

### 3. Métodos Privados (Helpers)

**Patrón**: Prefijo `_` para métodos internos que lanzan `ServiceError`

```python
async def _verify_rol_exists(self, rol_id: UUID) -> None:
    """Helper para verificar que un rol existe"""
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=rol_id)
    roles = await self.rol_repo.read(query)
    
    if not roles:
        raise ROL_NOT_FOUND(rol_id)

async def _verify_email_unique(self, email: str) -> None:
    """Helper para verificar que un email es único"""
    query = QueryFilter()
    query.add_condition("email", Operator.EQ, FieldKind.STRING, value=email)
    existing = await self.user_repo.read(query)
    
    if existing:
        raise USER_EMAIL_ALREADY_EXISTS(email)
```

## Orquestación de Múltiples Repositorios

Los servicios pueden usar múltiples repositorios para implementar lógica compleja:

```python
# services/classroom_service.py

class ClassroomService:
    def __init__(
        self,
        classroom_repo: Repository[Classroom],
        user_repo: Repository[User],
        course_class_repo: Repository[CourseClass]
    ):
        self.classroom_repo = classroom_repo
        self.user_repo = user_repo
        self.course_class_repo = course_class_repo
    
    async def create_classroom(self, input: CreateClassroomInput) -> Classroom:
        """
        Crea classroom validando múltiples entidades relacionadas
        
        Reglas de negocio:
        - El teacher debe existir
        - El course_class debe existir
        - La fecha de inicio debe ser anterior a la fecha de fin
        """
        # Validar teacher existe
        await self._verify_teacher_exists(input.teacher_id)
        
        # Validar course_class existe
        await self._verify_course_class_exists(input.course_class_id)
        
        # Validar fechas
        if input.start_date >= input.end_date:
            raise CLASSROOM_DATE_INVALID(input.start_date, input.end_date)
        
        # Crear classroom
        classroom_data = input.to_dict()
        classroom_data.update({
            "id": uuid4(),
            "status": ClassroomStatus.ACTIVE,
            "created_by": uuid4(),
            "updated_by": uuid4(),
            "created_at": int(time.time()),
            "updated_at": int(time.time())
        })
        
        new_classroom = Classroom.from_dict(classroom_data)
        return await self.classroom_repo.create(new_classroom)
    
    async def _verify_teacher_exists(self, teacher_id: UUID) -> None:
        """Verifica que el teacher existe"""
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=teacher_id)
        users = await self.user_repo.read(query)
        
        if not users:
            raise CLASSROOM_TEACHER_NOT_FOUND(teacher_id)
    
    async def _verify_course_class_exists(self, course_class_id: UUID) -> None:
        """Verifica que el course_class existe"""
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=course_class_id)
        courses = await self.course_class_repo.read(query)
        
        if not courses:
            raise COURSE_CLASS_NOT_FOUND(course_class_id)
```

## Servicios Transversales (No Asociados a Entidad)

Algunos servicios no están asociados a una entidad específica:

```python
# services/report_service.py

class ReportService:
    """
    Servicio transversal para generar reportes
    
    No está asociado a una entidad específica,
    pero usa múltiples repositorios
    """
    
    def __init__(
        self,
        attendance_repo: Repository[Attendance],
        session_repo: Repository[Session],
        classroom_repo: Repository[Classroom],
        user_repo: Repository[User]
    ):
        self.attendance_repo = attendance_repo
        self.session_repo = session_repo
        self.classroom_repo = classroom_repo
        self.user_repo = user_repo
    
    async def generate_attendance_report(
        self,
        classroom_id: UUID,
        start_date: int,
        end_date: int
    ) -> Dict[str, Any]:
        """
        Genera reporte de asistencia para un classroom
        
        Lógica de negocio compleja que consulta múltiples repositorios
        """
        # Obtener classroom
        classrooms = await self._get_classroom_by_id(classroom_id)
        if not classrooms:
            raise CLASSROOM_NOT_FOUND(classroom_id)
        
        classroom = classrooms[0]
        
        # Obtener sesiones en el rango de fechas
        query = QueryFilter()
        query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
        query.add_condition("date", Operator.GTE, FieldKind.INTEGER, value=start_date)
        query.add_condition("date", Operator.LTE, FieldKind.INTEGER, value=end_date)
        sessions = await self.session_repo.read(query)
        
        # Obtener asistencias
        # ... lógica compleja de reporte
        
        return {
            "classroom": classroom.to_dict(),
            "sessions_count": len(sessions),
            # ... más datos del reporte
        }
```

## Reglas de Negocio

Las reglas de negocio se implementan en los servicios:

### Validaciones Simples

```python
async def create_classroom(self, input: CreateClassroomInput) -> Classroom:
    # Validar fechas
    if input.start_date >= input.end_date:
        raise CLASSROOM_DATE_INVALID(input.start_date, input.end_date)
    
    # Crear...
```

### Validaciones con Otros Repositorios

```python
async def enroll_student(self, input: EnrollStudentInput) -> Enrollment:
    # Verificar que el estudiante existe
    students = await self._get_user_by_id(input.student_id)
    if not students:
        raise USER_NOT_FOUND(input.student_id)
    
    # Verificar que el classroom existe
    classrooms = await self._get_classroom_by_id(input.classroom_id)
    if not classrooms:
        raise CLASSROOM_NOT_FOUND(input.classroom_id)
    
    classroom = classrooms[0]
    
    # Verificar que el classroom está activo
    if classroom.status != ClassroomStatus.ACTIVE:
        raise CLASSROOM_NOT_ACTIVE(input.classroom_id)
    
    # Verificar que el estudiante no está ya inscrito
    await self._verify_not_enrolled(input.student_id, input.classroom_id)
    
    # Crear enrollment...
```

### Cálculos y Lógica Compleja

```python
async def calculate_attendance_percentage(
    self, 
    student_id: UUID, 
    classroom_id: UUID
) -> float:
    """
    Calcula el porcentaje de asistencia de un estudiante
    
    Regla de negocio:
    - Solo contar sesiones finalizadas
    - Asistencias con status PRESENT cuentan como 1
    - Asistencias con status LATE cuentan como 0.5
    """
    # Obtener todas las sesiones finalizadas del classroom
    query = QueryFilter()
    query.add_condition("classroom_id", Operator.EQ, FieldKind.UUID, value=classroom_id)
    query.add_condition("status", Operator.EQ, FieldKind.STRING, value="FINISHED")
    sessions = await self.session_repo.read(query)
    
    if not sessions:
        return 0.0
    
    # Obtener asistencias del estudiante
    session_ids = [s.id for s in sessions]
    query = QueryFilter()
    query.add_condition("student_id", Operator.EQ, FieldKind.UUID, value=student_id)
    query.add_condition("session_id", Operator.IN, FieldKind.UUID, values=session_ids)
    attendances = await self.attendance_repo.read(query)
    
    # Calcular puntos
    points = 0.0
    for attendance in attendances:
        if attendance.status == AttendanceStatus.PRESENT:
            points += 1.0
        elif attendance.status == AttendanceStatus.LATE:
            points += 0.5
    
    # Calcular porcentaje
    percentage = (points / len(sessions)) * 100
    return round(percentage, 2)
```

## Conversión de Excepciones

Los servicios siempre lanzan `ServiceError`, nunca excepciones de dominio:

```python
from domain.exceptions import DuplicateEntityError, EntityNotFoundError

async def create_user(self, input: CreateUserInput) -> User:
    try:
        return await self.user_repo.create(new_user)
    except DuplicateEntityError:
        # Convertir a ServiceError
        raise USER_EMAIL_ALREADY_EXISTS(input.email)

async def update_user(self, user_id: UUID, input: UpdateUserInput) -> User:
    try:
        return await self.user_repo.update(query, updated_user)
    except EntityNotFoundError:
        # Convertir a ServiceError
        raise USER_NOT_FOUND(user_id)
```

## Transacciones

**Decisión de diseño**: Por ahora, **no se manejan transacciones explícitas**. Cada operación de repositorio es atómica.

```python
# Cada operación es independiente
async def create_classroom_with_enrollment(
    self,
    classroom_input: CreateClassroomInput,
    student_id: UUID
):
    # Operación 1 (atómica)
    classroom = await self.create_classroom(classroom_input)
    
    # Operación 2 (atómica, independiente)
    enrollment = await self.enroll_student(EnrollStudentInput(
        student_id=student_id,
        classroom_id=classroom.id
    ))
    
    return classroom
```

Si en el futuro se necesitan transacciones, se implementarán a nivel de sesión de base de datos.

## Estructura de Archivos

```
services/
├── __init__.py
├── exceptions.py              # ServiceError
├── errors.py                  # Catálogo de errores
├── inputs/                    # Input objects
│   ├── __init__.py
│   ├── base.py
│   ├── user_inputs.py
│   └── ...
├── user_service.py           # UserService (asociado a User)
├── classroom_service.py      # ClassroomService (asociado a Classroom)
├── attendance_service.py     # AttendanceService (asociado a Attendance)
├── report_service.py         # ReportService (transversal)
└── ...
```

## Ventajas

✅ **Lógica centralizada**: Reglas de negocio en un solo lugar
✅ **Reutilizable**: Servicios usados por múltiples endpoints
✅ **Testeable**: Fácil mockear repositorios
✅ **Orquestación**: Coordina múltiples repositorios
✅ **Consistente**: Mismo patrón para todos los servicios
✅ **Type-safe**: Type hints claros
✅ **Flexible**: Soporta servicios transversales

## Consideraciones

### ⚠️ Lectura NO lanza excepciones

```python
# ✅ BIEN - Retorna lista vacía
async def get_user_by_id(self, user_id: UUID) -> List[User]:
    query = QueryFilter()
    query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
    return await self.user_repo.read(query)  # [] si no existe

# ❌ MAL - Lanzar excepción en lectura
async def get_user_by_id(self, user_id: UUID) -> User:
    users = await self.user_repo.read(query)
    if not users:
        raise USER_NOT_FOUND(user_id)  # NO hacer esto en lectura
    return users[0]
```

### ⚠️ Escritura SÍ lanza excepciones

```python
# ✅ BIEN - Lanzar ServiceError en escritura
async def update_user(self, user_id: UUID, input: UpdateUserInput) -> User:
    users = await self.get_user_by_id(user_id)
    
    if not users:
        raise USER_NOT_FOUND(user_id)  # SÍ lanzar en escritura
    
    # Actualizar...
```

### ⚠️ Servicios vs Repositorios

```python
# ❌ MAL - Lógica de negocio en repositorio
class UserRepository:
    async def create_user_with_validation(self, user: User):
        # Validar email único...  # NO
        return await self.create(user)

# ✅ BIEN - Lógica de negocio en servicio
class UserService:
    async def create_user(self, input: CreateUserInput):
        # Validar email único...  # SÍ
        return await self.user_repo.create(new_user)
```

### ⚠️ Helpers Privados

Usar métodos privados con prefijo `_` para:
- Validaciones repetitivas
- Consultas comunes
- Lógica auxiliar

```python
# Helpers privados con prefijo _
async def _verify_rol_exists(self, rol_id: UUID) -> None:
    pass

async def _get_user_by_id(self, user_id: UUID) -> List[User]:
    pass
```

## Resumen

- **Un servicio por entidad** (o transversal)
- **Lectura con QueryFilter**: Retorna `List[Entity]` (vacía si no hay)
- **Lectura NO lanza excepciones**: Solo retorna lista vacía
- **Escritura con Inputs**: Operaciones estructuradas
- **Escritura SÍ lanza ServiceError**: Para validaciones
- **Orquesta repositorios**: Coordina múltiples fuentes
- **Reglas de negocio**: Validaciones y lógica compleja
- **Helpers privados**: Prefijo `_` para código reutilizable
- **Convierte excepciones**: Dominio → ServiceError
- **Sin transacciones**: Cada operación es atómica
