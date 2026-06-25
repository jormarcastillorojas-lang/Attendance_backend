"""
FilterCondition - Condición individual de filtro

Representa una condición de filtro sobre un campo específico.
"""

from dataclasses import dataclass
from typing import Any, Optional, List
from domain.query.operators import Operator
from domain.query.field_kind import FieldKind


@dataclass
class FilterCondition:
    """
    Condición individual de filtro

    Representa una comparación de un campo con un valor usando un operador.

    Attributes:
        field_name: Nombre del campo a filtrar
        operator: Operador de comparación
        kind: Tipo de dato del campo
        value: Valor para comparar (para operadores simples)
        values: Lista de valores (para operadores IN, NOT_IN, BETWEEN)
        regex_options: Opciones para operador REGEX (opcional)

    Example:
        # Filtro simple: email = "user@example.com"
        condition = FilterCondition(
            field_name="email",
            operator=Operator.EQ,
            kind=FieldKind.STRING,
            value="user@example.com"
        )

        # Filtro IN: status IN ["active", "pending"]
        condition = FilterCondition(
            field_name="status",
            operator=Operator.IN,
            kind=FieldKind.STRING,
            values=["active", "pending"]
        )
    """

    field_name: str
    operator: Operator
    kind: FieldKind
    value: Optional[Any] = None
    values: Optional[List[Any]] = None
    regex_options: Optional[str] = None

    def __post_init__(self):
        """Valida que la condición tenga los parámetros necesarios"""
        # Operadores que requieren 'values'
        multi_value_operators = [Operator.IN, Operator.NOT_IN, Operator.BETWEEN]

        # Operadores que no requieren valor
        no_value_operators = [Operator.IS_NULL, Operator.IS_NOT_NULL]

        if self.operator in multi_value_operators:
            if not self.values:
                raise ValueError(f"Operator {self.operator} requires 'values' parameter")
        elif self.operator not in no_value_operators:
            if self.value is None:
                raise ValueError(f"Operator {self.operator} requires 'value' parameter")
