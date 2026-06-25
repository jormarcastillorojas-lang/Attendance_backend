"""
Script para ejecutar migraciones de base de datos

Ejecuta archivos SQL en orden numérico desde scripts/migrations/
"""

import asyncio
import sys
from pathlib import Path

# Agregar el directorio raíz al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import get_settings
from infrastructure.database.engine import init_engine, get_engine, dispose_engine
from sqlalchemy import text


async def run_migration(migration_file: Path):
    """
    Ejecuta un archivo de migración SQL
    
    Args:
        migration_file: Path al archivo SQL
    """
    print(f"\n{'='*60}")
    print(f"Ejecutando migración: {migration_file.name}")
    print(f"{'='*60}\n")
    
    # Leer contenido del archivo
    sql_content = migration_file.read_text()
    
    # Obtener engine
    engine = get_engine()
    
    # Ejecutar SQL
    async with engine.begin() as conn:
        # Dividir por statements (separados por ;)
        statements = [s.strip() for s in sql_content.split(';') if s.strip()]
        
        for i, statement in enumerate(statements, 1):
            if statement:
                print(f"Ejecutando statement {i}/{len(statements)}...")
                try:
                    await conn.execute(text(statement))
                    print(f"✓ Statement {i} ejecutado exitosamente")
                except Exception as e:
                    print(f"✗ Error en statement {i}: {e}")
                    raise
    
    print(f"\n✓ Migración {migration_file.name} completada exitosamente\n")


async def main():
    """Función principal"""
    try:
        # Cargar configuración
        settings = get_settings()
        print(f"\n{'='*60}")
        print("EJECUTOR DE MIGRACIONES - ATTENDANCE CONTROL")
        print(f"{'='*60}\n")
        print(f"Base de datos: {settings.DATABASE_URL.split('@')[1] if '@' in settings.DATABASE_URL else settings.DATABASE_URL}\n")
        
        # Inicializar engine
        init_engine(settings.DATABASE_URL)
        print("✓ Conexión a base de datos establecida\n")
        
        # Obtener archivos de migración
        migrations_dir = Path(__file__).parent / "migrations"
        migration_files = sorted(migrations_dir.glob("*.sql"))
        
        if not migration_files:
            print("⚠ No se encontraron archivos de migración")
            return
        
        print(f"Se encontraron {len(migration_files)} migración(es):\n")
        for mf in migration_files:
            print(f"  - {mf.name}")
        
        # Confirmar ejecución
        print(f"\n{'='*60}")
        response = input("¿Desea ejecutar estas migraciones? (s/n): ")
        if response.lower() not in ['s', 'si', 'yes', 'y']:
            print("\n✗ Migraciones canceladas por el usuario")
            return
        
        # Ejecutar migraciones
        for migration_file in migration_files:
            await run_migration(migration_file)
        
        print(f"{'='*60}")
        print(f"✓ TODAS LAS MIGRACIONES COMPLETADAS EXITOSAMENTE")
        print(f"{'='*60}\n")
        
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"✗ ERROR: {e}")
        print(f"{'='*60}\n")
        raise
    finally:
        # Liberar recursos
        await dispose_engine()
        print("✓ Recursos liberados\n")


if __name__ == "__main__":
    asyncio.run(main())
