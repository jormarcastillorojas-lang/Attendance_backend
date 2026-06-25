"""
Attendance Control API - Main Application

FastAPI application para el sistema de control de asistencia.
"""

from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.middleware.auth_middleware import AuthMiddleware
from api.routes import api_router
from config.services_factory import create_user_repository, create_rol_repository
from config.settings import get_settings
from infrastructure.database import session as db_session
from infrastructure.database.engine import dispose_engine, init_engine
from services.user.user_service import UserService
from services.exceptions import ServiceError


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle events para startup y shutdown
    
    Startup:
        - Inicializa el engine de base de datos
        - Inicializa el session factory
        - Crea usuario administrador por defecto
    
    Shutdown:
        - Libera recursos del engine
    """
    # Startup
    settings = get_settings()
    init_engine(
        settings.DATABASE_URL,
        echo=settings.DATABASE_ECHO,
        pool_size=settings.DATABASE_POOL_SIZE,
        max_overflow=settings.DATABASE_MAX_OVERFLOW
    )
    db_session.init_session_factory()
    
    # Guardar session factory en app.state para que el middleware pueda acceder
    app.state.db_session_factory = db_session.AsyncSessionLocal
    
    # Crear usuario administrador por defecto
    print("\n" + "="*60)
    print("Verificando usuario administrador...")
    print("="*60)
    
    async with db_session.AsyncSessionLocal() as db:
        user_repo = create_user_repository(db)
        rol_repo = create_rol_repository(db)
        user_service = UserService(
            user_repository=user_repo,
            rol_repository=rol_repo
        )
        
        admin = await user_service.create_default_admin(
            email=settings.ADMIN_EMAIL,
            password=settings.ADMIN_PASSWORD,
            first_name=settings.ADMIN_FIRST_NAME,
            last_name=settings.ADMIN_LAST_NAME,
            documentation_id=settings.ADMIN_DOCUMENTATION_ID,
            phone=settings.ADMIN_PHONE,
            rol_id=UUID(settings.ADMIN_ROL_ID)
        )
        
        if admin:
            print(f"✓ Usuario administrador creado: {admin.email}")
        else:
            print(f"✓ Usuario administrador ya existe: {settings.ADMIN_EMAIL}")
    
    print("="*60 + "\n")
    
    yield
    
    # Shutdown
    await dispose_engine()


# Crear aplicación FastAPI
app = FastAPI(
    title=get_settings().APP_NAME,
    version=get_settings().APP_VERSION,
    lifespan=lifespan
)

# Configurar CORS (debe ir antes del AuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Agregar middleware de autenticación
app.add_middleware(AuthMiddleware)


# ========== EXCEPTION HANDLERS ==========

# Mapeo de error codes a HTTP status codes
STATUS_CODE_MAP = {
    # Not Found (404)
    "USER_NOT_FOUND": 404,
    "ROL_NOT_FOUND": 404,
    "DEGREE_NOT_FOUND": 404,
    "CLASSROOM_NOT_FOUND": 404,
    "SESSION_NOT_FOUND": 404,
    
    # Conflict (409)
    "USER_EMAIL_ALREADY_EXISTS": 409,
    "USER_DOCUMENTATION_ID_ALREADY_EXISTS": 409,
    "DEGREE_NAME_ALREADY_EXISTS": 409,
    "STUDENT_ALREADY_ENROLLED": 409,
    "ATTENDANCE_ALREADY_REGISTERED": 409,
    
    # Forbidden (403)
    "UNAUTHORIZED_ACTION": 403,
    "USER_INACTIVE": 403,
    
    # Bad Request (400)
    "VALIDATION_ERROR": 400,
    "CLASSROOM_DATE_INVALID": 400,
    "USER_INVALID_PASSWORD": 400,
    "ATTENDANCE_OUTSIDE_TIME_WINDOW": 400,
    
    # Unprocessable Entity (422)
    "ROL_IN_USE": 422,
    "DEGREE_IN_USE": 422,
    "CLASSROOM_ALREADY_CLOSED": 422,
    "SESSION_ALREADY_FINISHED": 422,
    "CLASSROOM_STUDENT_LIMIT_REACHED": 422,
    "ATTENDANCE_SESSION_NOT_OPEN": 422,
    "STUDENT_NOT_ENROLLED": 422,
    "BUSINESS_RULE_VIOLATION": 422,
    "RESOURCE_CONFLICT": 422,
    
    # Internal Server Error (500)
    "INTERNAL_ERROR": 500,
}


@app.exception_handler(ServiceError)
async def service_error_handler(request: Request, exc: ServiceError):
    """
    Handler global para ServiceError
    
    Convierte ServiceError a respuesta JSON con el HTTP status code apropiado.
    """
    # Obtener status code del mapeo, default 400
    status_code = STATUS_CODE_MAP.get(exc.code, 400)
    
    return JSONResponse(
        status_code=status_code,
        content=exc.to_dict()
    )


# Incluir routers de la API
app.include_router(api_router)


@app.get("/")
def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "Attendance Control API",
        "version": get_settings().APP_VERSION
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
