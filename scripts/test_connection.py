"""
Script de prueba para verificar la conexión a la base de datos
y probar las capas implementadas.
"""

import asyncio
import sys
from pathlib import Path
from sqlalchemy import text

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import get_settings
from infrastructure.database.engine import init_engine, get_engine, dispose_engine
from infrastructure.database import session as db_session
from config.services_factory import create_rol_repository
from domain.query.query_filter import QueryFilter
from models.rol import Rol
import uuid
import time
        

async def test_database_connection():
    """Prueba la conexión a la base de datos"""
    print("=== Probando Conexión a Base de Datos ===\n")
    
    try:
        # Obtener configuración
        settings = get_settings()
        print("✓ Configuración cargada")
        print(f"  - Database URL: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else 'hidden'}")
        print(f"  - Pool Size: {settings.DATABASE_POOL_SIZE}")
        print(f"  - Debug: {settings.DEBUG}\n")
        
        # Inicializar engine
        init_engine(settings.DATABASE_URL)
        print("✓ Engine inicializado\n")
        
        # Obtener engine
        engine = get_engine()
        print("✓ Engine obtenido\n")
        
        # Probar conexión
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            print("✓ Conexión exitosa a la base de datos\n")
        
        # Inicializar session factory
        db_session.init_session_factory()
        print("✓ Session factory inicializado\n")
        
        async with db_session.AsyncSessionLocal() as session:
            result = await session.execute(text("SELECT COUNT(*) FROM rol"))
            count = result.scalar()
            print(f"✓ Query ejecutado exitosamente")
            print(f"  - Roles en la base de datos: {count}\n")
        
        print("=== ✓ Todas las pruebas pasaron exitosamente ===\n")
        
    except Exception as e:
        print(f"\n✗ Error: {e}\n")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Limpiar recursos
        await dispose_engine()
        print("✓ Recursos liberados")
    
    return True


async def test_repository_basic():
    """Prueba básica de un repositorio"""
    print("\n=== Probando Repositorio Básico ===\n")
    
    try:
        # Inicializar
        settings = get_settings()
        init_engine(settings.DATABASE_URL)
        db_session.init_session_factory()
        
        async with db_session.AsyncSessionLocal() as session:
            # Crear repositorio
            rol_repo = create_rol_repository(session)
            print("✓ Repositorio de Rol creado\n")
            
            # Leer todos los roles
            query = QueryFilter()
            roles = await rol_repo.read(query)
            print(f"✓ Roles encontrados: {len(roles)}")
            
            for rol in roles:
                print(f"  - {rol.name} (ID: {rol.id})")
            
            if len(roles) == 0:
                print("  ℹ No se encontraron roles, creando uno de prueba...\n")
                
                # Crear un rol de prueba
                nuevo_rol = Rol(
                    id=uuid.uuid4(),
                    name="Administrador",
                    created_at=int(time.time()),
                    updated_at=int(time.time())
                )
                
                created_rol = await rol_repo.create(nuevo_rol)
                print(f"✓ Rol creado exitosamente: {created_rol.name} (ID: {created_rol.id})\n")
            
            print("\n=== ✓ Prueba de repositorio exitosa ===\n")
        
        await dispose_engine()
        
    except Exception as e:
        print(f"\n✗ Error en prueba de repositorio: {e}\n")
        import traceback
        traceback.print_exc()
        return False
    
    return True


if __name__ == "__main__":
    print("\n" + "="*60)
    print("SCRIPT DE PRUEBA - ATTENDANCE CONTROL")
    print("="*60 + "\n")
    
    # Ejecutar pruebas
    success = asyncio.run(test_database_connection())
    
    if success:
        success = asyncio.run(test_repository_basic())
    
    if success:
        print("\n✓ Todas las pruebas completadas exitosamente\n")
        sys.exit(0)
    else:
        print("\n✗ Algunas pruebas fallaron\n")
        sys.exit(1)
