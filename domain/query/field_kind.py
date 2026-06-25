"""
FieldKind - Enum para tipos de datos de campos

Define los tipos de datos que pueden tener los campos en los filtros.
"""

from enum import Enum


class FieldKind(str, Enum):
    """
    Tipos de datos para campos en filtros

    Estos tipos se usan en FilterCondition para especificar
    el tipo de dato del campo que se está filtrando.
    """

    STRING = "string"      # Cadena de texto
    INTEGER = "integer"    # Número entero
    FLOAT = "float"        # Número decimal
    BOOLEAN = "boolean"    # Booleano (true/false)
    UUID = "uuid"          # UUID
    DATE = "date"          # Fecha (timestamp como integer)
    DATETIME = "datetime"  # Fecha y hora (timestamp como integer)
