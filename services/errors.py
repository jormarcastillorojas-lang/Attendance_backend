"""
Error Catalog - Catálogo centralizado de errores de servicios

Cada error es una función que retorna ServiceError con:
- code: Identificador único (UPPER_SNAKE_CASE)
- message: Mensaje estático en español
- extensions: Data dinámica relacionada al error

IMPORTANTE:
- Los mensajes NO deben tener interpolación
- Toda data dinámica va en extensions
- Los codes se usan como keys de traducción en frontend
"""

from typing import Dict, Any
from uuid import UUID
from services.exceptions import ServiceError


# ========== DEGREE ERRORS ==========

def DEGREE_NOT_FOUND(degree_id: UUID) -> ServiceError:
    """Título académico no encontrado"""
    return ServiceError(
        code="DEGREE_NOT_FOUND",
        message="Título académico no encontrado",
        extensions={"degree_id": str(degree_id)}
    )


def DEGREE_NAME_ALREADY_EXISTS(name: str) -> ServiceError:
    """Nombre de título académico ya existe"""
    return ServiceError(
        code="DEGREE_NAME_ALREADY_EXISTS",
        message="El nombre del título académico ya existe",
        extensions={"name": name, "field": "name"}
    )


def DEGREE_IN_USE(degree_id: UUID, teacher_count: int) -> ServiceError:
    """Título académico está en uso y no puede eliminarse"""
    return ServiceError(
        code="DEGREE_IN_USE",
        message="El título académico está en uso",
        extensions={"degree_id": str(degree_id), "teacher_count": teacher_count}
    )


# ========== USER ERRORS ==========

def USER_NOT_FOUND(user_id: UUID) -> ServiceError:
    """Usuario no encontrado"""
    return ServiceError(
        code="USER_NOT_FOUND",
        message="Usuario no encontrado",
        extensions={"user_id": str(user_id)}
    )


def USER_EMAIL_ALREADY_EXISTS(email: str) -> ServiceError:
    """Email de usuario ya existe"""
    return ServiceError(
        code="USER_EMAIL_ALREADY_EXISTS",
        message="El correo electrónico ya existe",
        extensions={"email": email, "field": "email"}
    )


def USER_DOCUMENTATION_ID_ALREADY_EXISTS(documentation_id: str) -> ServiceError:
    """Documentation ID ya existe"""
    return ServiceError(
        code="USER_DOCUMENTATION_ID_ALREADY_EXISTS",
        message="El documento de identidad ya existe",
        extensions={"documentation_id": documentation_id, "field": "documentation_id"}
    )


def USER_PHONE_ALREADY_EXISTS(phone: str) -> ServiceError:
    """Teléfono ya existe"""
    return ServiceError(
        code="USER_PHONE_ALREADY_EXISTS",
        message="El número de teléfono ya existe",
        extensions={"phone": phone, "field": "phone"}
    )


def USER_INVALID_PASSWORD() -> ServiceError:
    """Contraseña inválida"""
    return ServiceError(
        code="USER_INVALID_PASSWORD",
        message="Contraseña inválida",
        extensions={}
    )


def USER_INACTIVE(user_id: UUID) -> ServiceError:
    """Usuario inactivo"""
    return ServiceError(
        code="USER_INACTIVE",
        message="El usuario está inactivo",
        extensions={"user_id": str(user_id)}
    )


# ========== ROL ERRORS ==========

def ROL_NOT_FOUND(rol_id: UUID) -> ServiceError:
    """Rol no encontrado"""
    return ServiceError(
        code="ROL_NOT_FOUND",
        message="Rol no encontrado",
        extensions={"rol_id": str(rol_id)}
    )


def ROL_NAME_ALREADY_EXISTS(name: str) -> ServiceError:
    """Nombre de rol ya existe"""
    return ServiceError(
        code="ROL_NAME_ALREADY_EXISTS",
        message="El nombre del rol ya existe",
        extensions={"name": name, "field": "name"}
    )


def ROL_IN_USE(rol_id: UUID, user_count: int) -> ServiceError:
    """Rol está en uso y no puede eliminarse"""
    return ServiceError(
        code="ROL_IN_USE",
        message="El rol está en uso",
        extensions={"rol_id": str(rol_id), "user_count": user_count}
    )


# ========== TEACHER PROFILE ERRORS ==========

def TEACHER_PROFILE_NOT_FOUND(profile_id: UUID) -> ServiceError:
    """Perfil de profesor no encontrado"""
    return ServiceError(
        code="TEACHER_PROFILE_NOT_FOUND",
        message="Perfil de profesor no encontrado",
        extensions={"profile_id": str(profile_id)}
    )


def TEACHER_PROFILE_ALREADY_EXISTS(user_id: UUID) -> ServiceError:
    """Usuario ya tiene un perfil de profesor"""
    return ServiceError(
        code="TEACHER_PROFILE_ALREADY_EXISTS",
        message="El usuario ya tiene un perfil de profesor",
        extensions={"user_id": str(user_id), "field": "user_id"}
    )


def TEACHER_PROFILE_USER_NOT_FOUND(user_id: UUID) -> ServiceError:
    """Usuario no encontrado para crear perfil"""
    return ServiceError(
        code="TEACHER_PROFILE_USER_NOT_FOUND",
        message="Usuario no encontrado",
        extensions={"user_id": str(user_id), "field": "user_id"}
    )


def TEACHER_PROFILE_DEGREE_NOT_FOUND(degree_id: UUID) -> ServiceError:
    """Título académico no encontrado para perfil"""
    return ServiceError(
        code="TEACHER_PROFILE_DEGREE_NOT_FOUND",
        message="Título académico no encontrado",
        extensions={"degree_id": str(degree_id), "field": "degree_id"}
    )


# ========== CLASSROOM ERRORS ==========

def CLASSROOM_NOT_FOUND(classroom_id: UUID) -> ServiceError:
    """Classroom no encontrado"""
    return ServiceError(
        code="CLASSROOM_NOT_FOUND",
        message="Clase no encontrada",
        extensions={"classroom_id": str(classroom_id)}
    )


def CLASSROOM_DATE_INVALID(start_date: int, end_date: int) -> ServiceError:
    """Fechas de classroom inválidas"""
    return ServiceError(
        code="CLASSROOM_DATE_INVALID",
        message="La fecha de inicio debe ser anterior a la fecha de fin",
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
        message="Profesor no encontrado",
        extensions={"teacher_id": str(teacher_id), "field": "teacher_id"}
    )


def CLASSROOM_ALREADY_CLOSED(classroom_id: UUID) -> ServiceError:
    """Classroom ya está cerrado"""
    return ServiceError(
        code="CLASSROOM_ALREADY_CLOSED",
        message="La clase ya está cerrada",
        extensions={"classroom_id": str(classroom_id)}
    )


def CLASSROOM_STUDENT_LIMIT_REACHED(classroom_id: UUID, max_students: int) -> ServiceError:
    """Límite de estudiantes alcanzado"""
    return ServiceError(
        code="CLASSROOM_STUDENT_LIMIT_REACHED",
        message="Se alcanzó el límite de estudiantes",
        extensions={"classroom_id": str(classroom_id), "max_students": max_students}
    )


# ========== ATTENDANCE ERRORS ==========

def ATTENDANCE_ALREADY_REGISTERED(student_id: UUID, session_id: UUID) -> ServiceError:
    """Asistencia ya registrada"""
    return ServiceError(
        code="ATTENDANCE_ALREADY_REGISTERED",
        message="La asistencia ya fue registrada",
        extensions={
            "student_id": str(student_id),
            "session_id": str(session_id)
        }
    )


def ATTENDANCE_SESSION_NOT_OPEN(session_id: UUID) -> ServiceError:
    """Sesión no está abierta"""
    return ServiceError(
        code="ATTENDANCE_SESSION_NOT_OPEN",
        message="La sesión no está abierta",
        extensions={"session_id": str(session_id)}
    )


def ATTENDANCE_OUTSIDE_TIME_WINDOW(session_id: UUID, current_time: int) -> ServiceError:
    """Fuera del horario de registro de asistencia"""
    return ServiceError(
        code="ATTENDANCE_OUTSIDE_TIME_WINDOW",
        message="Fuera del horario de registro de asistencia",
        extensions={"session_id": str(session_id), "current_time": current_time}
    )


# ========== SESSION ERRORS ==========

def SESSION_NOT_FOUND(session_id: UUID) -> ServiceError:
    """Sesión no encontrada"""
    return ServiceError(
        code="SESSION_NOT_FOUND",
        message="Sesión no encontrada",
        extensions={"session_id": str(session_id)}
    )


def SESSION_ALREADY_FINISHED(session_id: UUID) -> ServiceError:
    """Sesión ya finalizada"""
    return ServiceError(
        code="SESSION_ALREADY_FINISHED",
        message="La sesión ya finalizó",
        extensions={"session_id": str(session_id)}
    )


# ========== ENROLLMENT ERRORS ==========

def STUDENT_NOT_ENROLLED(student_id: UUID, classroom_id: UUID) -> ServiceError:
    """Estudiante no está inscrito en el classroom"""
    return ServiceError(
        code="STUDENT_NOT_ENROLLED",
        message="El estudiante no está inscrito en la clase",
        extensions={
            "student_id": str(student_id),
            "classroom_id": str(classroom_id)
        }
    )


def STUDENT_ALREADY_ENROLLED(student_id: UUID, classroom_id: UUID) -> ServiceError:
    """Estudiante ya está inscrito"""
    return ServiceError(
        code="STUDENT_ALREADY_ENROLLED",
        message="El estudiante ya está inscrito",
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
        message="Violación de regla de negocio",
        extensions={"rule": rule, **details}
    )


def VALIDATION_ERROR(field: str, reason: str) -> ServiceError:
    """Error de validación genérico"""
    return ServiceError(
        code="VALIDATION_ERROR",
        message="Error de validación",
        extensions={"field": field, "reason": reason}
    )


def UNAUTHORIZED_ACTION(action: str, resource: str) -> ServiceError:
    """Acción no autorizada"""
    return ServiceError(
        code="UNAUTHORIZED_ACTION",
        message="Acción no autorizada",
        extensions={"action": action, "resource": resource}
    )


def RESOURCE_CONFLICT(resource: str, details: Dict[str, Any]) -> ServiceError:
    """Conflicto con recurso"""
    return ServiceError(
        code="RESOURCE_CONFLICT",
        message="Conflicto con el recurso",
        extensions={"resource": resource, **details}
    )


def INTERNAL_ERROR(details: Dict[str, Any]) -> ServiceError:
    """Error interno del servidor"""
    return ServiceError(
        code="INTERNAL_ERROR",
        message="Error interno del servidor",
        extensions=details
    )


# ========== COURSE CLASS ERRORS ==========

def COURSE_CLASS_NOT_FOUND(course_id: UUID) -> ServiceError:
    """Curso/Materia no encontrado"""
    return ServiceError(
        code="COURSE_CLASS_NOT_FOUND",
        message="Curso/Materia no encontrado",
        extensions={"course_id": str(course_id)}
    )


def COURSE_CLASS_NAME_ALREADY_EXISTS(name: str) -> ServiceError:
    """Nombre de curso/materia ya existe"""
    return ServiceError(
        code="COURSE_CLASS_NAME_ALREADY_EXISTS",
        message="El nombre del curso/materia ya existe",
        extensions={"name": name, "field": "name"}
    )


def COURSE_CLASS_IN_USE(course_id: UUID, classroom_count: int) -> ServiceError:
    """Curso/Materia está en uso y no puede eliminarse"""
    return ServiceError(
        code="COURSE_CLASS_IN_USE",
        message="El curso/materia está en uso",
        extensions={"course_id": str(course_id), "classroom_count": classroom_count}
    )


# ========== CLASSROOM USER ERRORS ==========

def USER_ALREADY_ENROLLED(user_id: UUID, classroom_id: UUID) -> ServiceError:
    """Usuario ya está inscrito en el classroom"""
    return ServiceError(
        code="USER_ALREADY_ENROLLED",
        message="El usuario ya está inscrito en esta clase",
        extensions={
            "user_id": str(user_id),
            "classroom_id": str(classroom_id)
        }
    )


def USER_NOT_ENROLLED(user_id: UUID, classroom_id: UUID) -> ServiceError:
    """Usuario no está inscrito en el classroom"""
    return ServiceError(
        code="USER_NOT_ENROLLED",
        message="El usuario no está inscrito en esta clase",
        extensions={
            "user_id": str(user_id),
            "classroom_id": str(classroom_id)
        }
    )


# ========== ATTENDANCE SESSION ERRORS ==========

def SESSION_NOT_FOUND(session_id: UUID) -> ServiceError:
    """Sesión de asistencia no encontrada"""
    return ServiceError(
        code="SESSION_NOT_FOUND",
        message="Sesión de asistencia no encontrada",
        extensions={"session_id": str(session_id)}
    )


def SESSION_ALREADY_FINISHED(session_id: UUID) -> ServiceError:
    """Sesión ya está finalizada"""
    return ServiceError(
        code="SESSION_ALREADY_FINISHED",
        message="La sesión ya está finalizada",
        extensions={"session_id": str(session_id)}
    )


def SESSION_ALREADY_OPEN(classroom_id: UUID) -> ServiceError:
    """Ya existe una sesión abierta en el classroom"""
    return ServiceError(
        code="SESSION_ALREADY_OPEN",
        message="Ya existe una sesión abierta en esta clase",
        extensions={"classroom_id": str(classroom_id)}
    )


def TEACHER_NOT_AUTHORIZED(user_id: UUID, classroom_id: UUID) -> ServiceError:
    """Usuario no autorizado para esta operación en el classroom"""
    return ServiceError(
        code="TEACHER_NOT_AUTHORIZED",
        message="No tienes autorización para realizar esta operación en esta clase",
        extensions={
            "user_id": str(user_id),
            "classroom_id": str(classroom_id)
        }
    )


def USER_NOT_TEACHER(user_id: UUID) -> ServiceError:
    """Usuario no tiene perfil de profesor"""
    return ServiceError(
        code="USER_NOT_TEACHER",
        message="El usuario no tiene un perfil de profesor",
        extensions={"user_id": str(user_id)}
    )


def UNAUTHORIZED() -> ServiceError:
    """Usuario no autenticado"""
    return ServiceError(
        code="UNAUTHORIZED",
        message="Usuario no autenticado",
        extensions={}
    )


# ========== ATTENDANCE ERRORS ==========

def ATTENDANCE_NOT_FOUND(classroom_user_id: UUID, session_id: UUID) -> ServiceError:
    """Registro de asistencia no encontrado"""
    return ServiceError(
        code="ATTENDANCE_NOT_FOUND",
        message="Registro de asistencia no encontrado",
        extensions={
            "classroom_user_id": str(classroom_user_id),
            "session_id": str(session_id)
        }
    )


def STUDENT_ALREADY_CHECKED_IN(classroom_user_id: UUID) -> ServiceError:
    """Estudiante ya registró check-in"""
    return ServiceError(
        code="STUDENT_ALREADY_CHECKED_IN",
        message="El estudiante ya registró check-in",
        extensions={"classroom_user_id": str(classroom_user_id)}
    )


def ATTENDANCE_ALREADY_JUSTIFIED(classroom_user_id: UUID) -> ServiceError:
    """Ausencia ya fue justificada"""
    return ServiceError(
        code="ATTENDANCE_ALREADY_JUSTIFIED",
        message="La ausencia del estudiante ya fue justificada",
        extensions={"classroom_user_id": str(classroom_user_id)}
    )
