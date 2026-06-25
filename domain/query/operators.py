"""
Operators - Enums para operadores de comparación y lógicos

Define los operadores disponibles para construir queries.
"""

from enum import Enum


class Operator(str, Enum):
    """
    Operadores de comparación para filtros

    Estos operadores se usan en FilterCondition para especificar
    cómo comparar un campo con un valor.
    """

    # Operadores de igualdad
    EQ = "eq"              # Equal (=)
    NE = "ne"              # Not Equal (!=)

    # Operadores de comparación
    GT = "gt"              # Greater Than (>)
    GTE = "gte"            # Greater Than or Equal (>=)
    LT = "lt"              # Less Than (<)
    LTE = "lte"            # Less Than or Equal (<=)

    # Operadores de pertenencia
    IN = "in"              # In (valor en lista)
    NOT_IN = "not_in"      # Not In (valor no en lista)

    # Operadores de texto
    LIKE = "like"          # Like (coincidencia de patrón, case-sensitive)
    ILIKE = "ilike"        # ILike (coincidencia de patrón, case-insensitive)
    REGEX = "regex"        # Regex (expresión regular)

    # Operadores de nulidad
    IS_NULL = "is_null"    # Is Null
    IS_NOT_NULL = "is_not_null"  # Is Not Null

    # Operadores de rango
    BETWEEN = "between"    # Between (entre dos valores)


class LogicalOperator(str, Enum):
    """
    Operadores lógicos para combinar condiciones

    Estos operadores se usan en QueryFilter para especificar
    cómo combinar múltiples FilterCondition.
    """

    AND = "and"    # Todas las condiciones deben cumplirse
    OR = "or"      # Al menos una condición debe cumplirse
    NOT = "not"    # Ninguna condición debe cumplirse
