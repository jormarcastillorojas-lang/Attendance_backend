"""
Script simple para pruebas rápidas del código
Úsalo para probar repositorios, servicios y modelos
"""

import asyncio
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))


async def main():
    """
    Función principal para tus pruebas
    Modifica este código según lo que necesites probar
    """
    from config.settings import get_settings
    from infrastructure.database.engine import init_engine, dispose_engine
    from infrastructure.database import session as db_session
    from config.services_factory import create_rol_repository
    from domain.query.query_filter import QueryFilter
    
    print("\n=== Iniciando Pruebas ===\n")
    
    try:
        # 1. Cargar configuración
        settings = get_settings()
        print("✓ Configuración cargada")
        print(f"  Database: {settings.DATABASE_URL.split('@')[-1]}\n")
        
        # 2. Inicializar base de datos
        init_engine(settings.DATABASE_URL)
        print("✓ Conexión a base de datos establecida\n")
        
        # 3. Inicializar session factory
        db_session.init_session_factory()
        print("✓ Session factory inicializado\n")
        
        # 4. Ejemplo: Usar un repositorio
        async with db_session.AsyncSessionLocal() as session:
            # Crear repositorio de roles
            rol_repo = create_rol_repository(session)
            
            # Leer todos los roles
            query = QueryFilter()
            roles = await rol_repo.read(query)
            
            print(f"✓ Roles encontrados: {len(roles)}")
            for rol in roles:
                print(f"  - {rol.name}")
            print()
        
        # AQUÍ PUEDES AGREGAR TUS PROPIAS PRUEBAS
        # Ejemplo:
        # async with db_session.AsyncSessionLocal() as session:
        #     user_repo = create_user_repository(session)
        #     # ... tu código de prueba
        
        print("✓ Pruebas completadas exitosamente\n")
        
    except Exception as e:
        print(f"\n✗ Error: {e}\n")
        import traceback
        traceback.print_exc()
    finally:
        # Limpiar recursos
        await dispose_engine()
        print("✓ Recursos liberados\n")


if __name__ == "__main__":
    asyncio.run(main())
