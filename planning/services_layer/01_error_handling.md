# Error Handling - Manejo de Errores en Services

## Definición

El manejo de errores en la capa de servicios está diseñado para ser **consistente**, **traducible** y **estructurado**, siguiendo un patrón similar a GraphQL.

## Principios de Diseño

1. **Una sola clase de excepción**: `ServiceError`
2. **Mensajes estáticos**: Sin interpolación para soporte i18n
3. **Data dinámica en extensions**: Toda información variable va en `extensions`
4. **Errores predefinidos**: Catálogo centralizado de errores
5. **Code único**: Identificador para traducción en frontend

## Clase ServiceError

```python
# services/exceptions.py

from typing import Optional, Dict, Any
from dataclasses import dataclass, field

@dataclass
class ServiceError(Exception):
    """
    Excepción única para todos los errores de servicios
    
    Estructura similar a errores de GraphQL:
    {
        "code": "USER_NOT_FOUND",
        "message": "User not found",
        "extensions": {
            "user_id": "550e8400-e29b-41d4-a716-446655440000"
        }
    }
    
    Características:
    - code: Identificador único del error (para traducción)
    - message: Mensaje estático en inglés (sin interpolación)
    - extensions: Diccionario con data dinámica adicional
    """
    code: str
    message: str
    extensions: Optional[Dict[str, Any]] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """
        Convierte el error a diccionario para serialización
        
        Returns:
            Diccionario con code, message y extensions
            
        Example:
            {
                "code": "USER_NOT_FOUND",
                "message": "User not found",
                "extensions": {"user_id": "550e8400-..."}
            }
        """
        result = {
            "code": self.code,
            "message": self.message
        }
        if self.extensions:
            result["extensions"] = self.extensions
        return result
    
    def __str__(self) -> str:
        """String representation del error"""
        return f"{self.code}: {self.message}"
```

## Catálogo de Errores Predefinidos

```python
# services/errors.py

"""
Catálogo centralizado de errores de servicios

Cada error es una función que retorna ServiceError con:
- code: Identificador único (UPPER_SNAKE_CASE)
- message: Mensaje estático en inglés (sin interpolación)
- extensions: Data dinámica relacionada al error

IMPORTANTE:
- Los mensajes NO deben tener interpolación
- Toda data dinámica va en extensions
- Los codes se usan como keys de traducción en frontend
"""

from typing import Dict, Any
from uuid import UUID
from services.exceptions import ServiceError

# ========== USER ERRORS ==========

def USER_NOT_FOUND(user_id: UUID) -> ServiceError:
    """Usuario no encontrado"""
    return ServiceError(
        code="USER_NOT_FOUND",
        message="User not found",
        extensions={"user_id": str(user_id)}
    )

def USER_EMAIL_ALREADY_EXISTS(email: str) -> ServiceError:
    """Email de usuario ya existe"""
    return ServiceError(
        code="USER_EMAIL_ALREADY_EXISTS",
        message="Email already exists",
        extensions={"email": email, "field": "email"}
    )

def USER_DOCUMENTATION_ID_ALREADY_EXISTS(documentation_id: str) -> ServiceError:
    """Documentation ID ya existe"""
    return ServiceError(
        code="USER_DOCUMENTATION_ID_ALREADY_EXISTS",
        message="Documentation ID already exists",
        extensions={"documentation_id": documentation_id, "field": "documentation_id"}
    )

def USER_INVALID_PASSWORD() -> ServiceError:
    """Contraseña inválida"""
    return ServiceError(
        code="USER_INVALID_PASSWORD",
        message="Invalid password",
        extensions={}
    )

def USER_INACTIVE(user_id: UUID) -> ServiceError:
    """Usuario inactivo"""
    return ServiceError(
        code="USER_INACTIVE",
        message="User is inactive",
        extensions={"user_id": str(user_id)}
    )

# ========== ROL ERRORS ==========

def ROL_NOT_FOUND(rol_id: UUID) -> ServiceError:
    """Rol no encontrado"""
    return ServiceError(
        code="ROL_NOT_FOUND",
        message="Rol not found",
        extensions={"rol_id": str(rol_id)}
    )

def ROL_IN_USE(rol_id: UUID, user_count: int) -> ServiceError:
    """Rol está en uso y no puede eliminarse"""
    return ServiceError(
        code="ROL_IN_USE",
        message="Rol is in use",
        extensions={"rol_id": str(rol_id), "user_count": user_count}
    )

# ========== CLASSROOM ERRORS ==========

def CLASSROOM_NOT_FOUND(classroom_id: UUID) -> ServiceError:
    """Classroom no encontrado"""
    return ServiceError(
        code="CLASSROOM_NOT_FOUND",
        message="Classroom not found",
        extensions={"classroom_id": str(classroom_id)}
    )

def CLASSROOM_DATE_INVALID(start_date: int, end_date: int) -> ServiceError:
    """Fechas de classroom inválidas"""
    return ServiceError(
        code="CLASSROOM_DATE_INVALID",
        message="Start date must be before end date",
        extensions={
            "start_date": start_date,
            "end_date": end_date,
            "fields": ["start_date", "end_date"]
        }
    )

def CLASSROOM_TEACHER_NOT_FOUND(teacher_id: UUID) -> ServiceError:
    """Teacher no encontrado"""
    return ServiceError(
        code="CLASSROOM_TEACHER_NOT_FOUND",
        message="Teacher not found",
        extensions={"teacher_id": str(teacher_id), "field": "teacher_id"}
    )

def CLASSROOM_ALREADY_CLOSED(classroom_id: UUID) -> ServiceError:
    """Classroom ya está cerrado"""
    return ServiceError(
        code="CLASSROOM_ALREADY_CLOSED",
        message="Classroom is already closed",
        extensions={"classroom_id": str(classroom_id)}
    )

def CLASSROOM_STUDENT_LIMIT_REACHED(classroom_id: UUID, max_students: int) -> ServiceError:
    """Límite de estudiantes alcanzado"""
    return ServiceError(
        code="CLASSROOM_STUDENT_LIMIT_REACHED",
        message="Student limit reached",
        extensions={"classroom_id": str(classroom_id), "max_students": max_students}
    )

# ========== ATTENDANCE ERRORS ==========

def ATTENDANCE_ALREADY_REGISTERED(student_id: UUID, session_id: UUID) -> ServiceError:
    """Asistencia ya registrada"""
    return ServiceError(
        code="ATTENDANCE_ALREADY_REGISTERED",
        message="Attendance already registered",
        extensions={
            "student_id": str(student_id),
            "session_id": str(session_id)
        }
    )

def ATTENDANCE_SESSION_NOT_OPEN(session_id: UUID) -> ServiceError:
    """Sesión no está abierta"""
    return ServiceError(
        code="ATTENDANCE_SESSION_NOT_OPEN",
        message="Session is not open",
        extensions={"session_id": str(session_id)}
    )

def ATTENDANCE_OUTSIDE_TIME_WINDOW(session_id: UUID, current_time: int) -> ServiceError:
    """Fuera del horario de registro de asistencia"""
    return ServiceError(
        code="ATTENDANCE_OUTSIDE_TIME_WINDOW",
        message="Outside attendance time window",
        extensions={"session_id": str(session_id), "current_time": current_time}
    )

# ========== SESSION ERRORS ==========

def SESSION_NOT_FOUND(session_id: UUID) -> ServiceError:
    """Sesión no encontrada"""
    return ServiceError(
        code="SESSION_NOT_FOUND",
        message="Session not found",
        extensions={"session_id": str(session_id)}
    )

def SESSION_ALREADY_FINISHED(session_id: UUID) -> ServiceError:
    """Sesión ya finalizada"""
    return ServiceError(
        code="SESSION_ALREADY_FINISHED",
        message="Session already finished",
        extensions={"session_id": str(session_id)}
    )

# ========== ENROLLMENT ERRORS ==========

def STUDENT_NOT_ENROLLED(student_id: UUID, classroom_id: UUID) -> ServiceError:
    """Estudiante no está inscrito en el classroom"""
    return ServiceError(
        code="STUDENT_NOT_ENROLLED",
        message="Student not enrolled in classroom",
        extensions={
            "student_id": str(student_id),
            "classroom_id": str(classroom_id)
        }
    )

def STUDENT_ALREADY_ENROLLED(student_id: UUID, classroom_id: UUID) -> ServiceError:
    """Estudiante ya está inscrito"""
    return ServiceError(
        code="STUDENT_ALREADY_ENROLLED",
        message="Student already enrolled",
        extensions={
            "student_id": str(student_id),
            "classroom_id": str(classroom_id)
        }
    )

# ========== GENERIC ERRORS ==========

def BUSINESS_RULE_VIOLATION(rule: str, details: Dict[str, Any]) -> ServiceError:
    """Violación de regla de negocio genérica"""
    return ServiceError(
        code="BUSINESS_RULE_VIOLATION",
        message="Business rule violation",
        extensions={"rule": rule, **details}
    )

def VALIDATION_ERROR(field: str, reason: str) -> ServiceError:
    """Error de validación genérico"""
    return ServiceError(
        code="VALIDATION_ERROR",
        message="Validation error",
        extensions={"field": field, "reason": reason}
    )

def UNAUTHORIZED_ACTION(action: str, resource: str) -> ServiceError:
    """Acción no autorizada"""
    return ServiceError(
        code="UNAUTHORIZED_ACTION",
        message="Unauthorized action",
        extensions={"action": action, "resource": resource}
    )

def RESOURCE_CONFLICT(resource: str, details: Dict[str, Any]) -> ServiceError:
    """Conflicto con recurso"""
    return ServiceError(
        code="RESOURCE_CONFLICT",
        message="Resource conflict",
        extensions={"resource": resource, **details}
    )

def INTERNAL_ERROR(details: Dict[str, Any]) -> ServiceError:
    """Error interno del servidor"""
    return ServiceError(
        code="INTERNAL_ERROR",
        message="Internal server error",
        extensions=details
    )
```

## Uso en Servicios

### Ejemplo: UserService

```python
# services/user_service.py

from services.exceptions import ServiceError
from services.errors import (
    USER_NOT_FOUND,
    USER_EMAIL_ALREADY_EXISTS,
    ROL_NOT_FOUND
)

class UserService:
    async def get_user_by_id(self, user_id: UUID) -> User:
        """
        Obtiene usuario por ID
        
        Raises:
            ServiceError: Con code USER_NOT_FOUND si no existe
        """
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=user_id)
        
        users = await self.user_repo.read(query)
        
        if not users:
            raise USER_NOT_FOUND(user_id)  # Lanza ServiceError
        
        return users[0]
    
    async def create_user(self, input: CreateUserInput) -> User:
        """
        Crea usuario
        
        Raises:
            ServiceError: Con code ROL_NOT_FOUND o USER_EMAIL_ALREADY_EXISTS
        """
        # Verificar que el rol existe
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=input.rol_id)
        roles = await self.rol_repo.read(query)
        
        if not roles:
            raise ROL_NOT_FOUND(input.rol_id)
        
        # Verificar que el email no existe
        query = QueryFilter()
        query.add_condition("email", Operator.EQ, FieldKind.STRING, value=input.email)
        existing = await self.user_repo.read(query)
        
        if existing:
            raise USER_EMAIL_ALREADY_EXISTS(input.email)
        
        # Crear usuario...
```

## Conversión de Excepciones de Dominio

Los servicios convierten excepciones de dominio a `ServiceError`:

```python
from domain.exceptions import DuplicateEntityError, EntityNotFoundError

try:
    user = await self.user_repo.create(new_user)
except DuplicateEntityError:
    # Convertir a ServiceError
    raise USER_EMAIL_ALREADY_EXISTS(input.email)
except EntityNotFoundError:
    # Convertir a ServiceError
    raise USER_NOT_FOUND(user_id)
```

## Manejo en FastAPI

```python
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from services.exceptions import ServiceError

app = FastAPI()

@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError):
    """Handler global para ServiceError"""
    return JSONResponse(
        status_code=400,  # O mapear según el code
        content=exc.to_dict()
    )

# Mapeo de codes a HTTP status
STATUS_CODE_MAP = {
    "USER_NOT_FOUND": 404,
    "CLASSROOM_NOT_FOUND": 404,
    "USER_EMAIL_ALREADY_EXISTS": 409,
    "UNAUTHORIZED_ACTION": 403,
    "VALIDATION_ERROR": 400,
    # ...
}
```

## Respuesta de Error

```json
{
  "code": "USER_NOT_FOUND",
  "message": "User not found",
  "extensions": {
    "user_id": "550e8400-e29b-41d4-a716-446655440000"
  }
}
```

## Soporte i18n en Frontend

```typescript
// Frontend - Traducciones
const translations = {
  en: {
    errors: {
      USER_NOT_FOUND: "User not found",
      USER_EMAIL_ALREADY_EXISTS: "Email already exists",
      CLASSROOM_DATE_INVALID: "Start date must be before end date",
    }
  },
  es: {
    errors: {
      USER_NOT_FOUND: "Usuario no encontrado",
      USER_EMAIL_ALREADY_EXISTS: "El email ya existe",
      CLASSROOM_DATE_INVALID: "La fecha de inicio debe ser anterior a la fecha de fin",
    }
  }
};

// Uso
function displayError(error: ServiceError) {
  // Traducir mensaje usando code
  const translatedMessage = t(`errors.${error.code}`);
  
  // Usar extensions para información adicional
  console.log(translatedMessage);
  console.log("Details:", error.extensions);
}
```

## Ventajas

✅ **Consistente**: Mismo formato para todos los errores
✅ **Traducible**: Mensajes estáticos permiten i18n
✅ **Estructurado**: Code + message + extensions
✅ **Centralizado**: Todos los errores en un archivo
✅ **Type-safe**: Funciones con parámetros tipados
✅ **Extensible**: Fácil agregar nuevos errores
✅ **Debuggeable**: Extensions contiene toda la información relevante

## Consideraciones

### ⚠️ Mensajes Estáticos
NUNCA interpolar valores en los mensajes:

```python
# ❌ MAL - Interpolación en mensaje
message=f"User {user_id} not found"

# ✅ BIEN - Mensaje estático, data en extensions
message="User not found"
extensions={"user_id": str(user_id)}
```

### ⚠️ Codes Únicos
Cada error debe tener un code único y descriptivo:

```python
# ✅ BIEN - Descriptivo
code="USER_EMAIL_ALREADY_EXISTS"

# ❌ MAL - Genérico
code="ERROR"
```

### ⚠️ Extensions Serializables
Solo incluir data serializable en extensions:

```python
# ✅ BIEN
extensions={"user_id": str(uuid_obj)}

# ❌ MAL
extensions={"user": user_object}  # No serializable
```

## Resumen

- **Clase única**: `ServiceError` para todos los errores
- **Mensajes estáticos**: Sin interpolación para i18n
- **Extensions**: Data dinámica adicional
- **Catálogo centralizado**: `services/errors.py`
- **Code como key**: Para traducción en frontend
- **Conversión**: Excepciones de dominio → ServiceError
