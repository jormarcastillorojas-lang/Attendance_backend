#!/bin/bash

# Script para inicializar la base de datos

set -e

echo "=== Inicializando Base de Datos ==="

# Variables de configuración
DB_NAME="attendance_db"
DB_USER="postgres"
DB_HOST="localhost"
DB_PORT="5432"

# Verificar si la base de datos existe
echo "Verificando si la base de datos existe..."
DB_EXISTS=$(psql -h $DB_HOST -U $DB_USER -p $DB_PORT -tAc "SELECT 1 FROM pg_database WHERE datname='$DB_NAME'")

if [ "$DB_EXISTS" = "1" ]; then
    echo "La base de datos '$DB_NAME' ya existe."
    read -p "¿Deseas eliminarla y recrearla? (y/n): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Eliminando base de datos existente..."
        psql -h $DB_HOST -U $DB_USER -p $DB_PORT -c "DROP DATABASE $DB_NAME;"
    else
        echo "Operación cancelada."
        exit 0
    fi
fi

# Crear la base de datos
echo "Creando base de datos '$DB_NAME'..."
psql -h $DB_HOST -U $DB_USER -p $DB_PORT -c "CREATE DATABASE $DB_NAME;"

# Ejecutar el script SQL
echo "Ejecutando script SQL..."
psql -h $DB_HOST -U $DB_USER -p $DB_PORT -d $DB_NAME -f "attendance control final (2).sql"

echo "=== Base de datos inicializada correctamente ==="
