"""
QueryFilter - Objeto principal para parametrizar consultas

Combina múltiples condiciones de filtro con paginación y ordenamiento.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any
from domain.query.operators import Operator, LogicalOperator
from domain.query.field_kind import FieldKind
from domain.query.filter_condition import FilterCondition


@dataclass
class QueryFilter:
    """
    Objeto principal para parametrizar consultas

    Combina múltiples FilterCondition con operadores lógicos,
    y permite especificar paginación y ordenamiento.

    Attributes:
        conditions: Lista de condiciones de filtro
        logical_operator: Operador lógico para combinar condiciones (default: AND)
        limit: Límite de resultados (paginación)
        offset: Offset de resultados (paginación)
        order_by: Campo por el cual ordenar
        order_desc: Si True, orden descendente; si False, ascendente

    Example:
        # Crear query con múltiples condiciones
        query = QueryFilter()
        query.add_condition("status", Operator.EQ, FieldKind.STRING, value="active")
        query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
        query.set_pagination(limit=50, offset=0)
        query.set_order("created_at", desc=True)
    """

    conditions: List[FilterCondition] = field(default_factory=list)
    logical_operator: LogicalOperator = LogicalOperator.AND
    limit: Optional[int] = None
    offset: Optional[int] = None
    order_by: Optional[str] = None
    order_desc: bool = False

    def add_condition(
        self,
        field_name: str,
        operator: Operator,
        kind: FieldKind,
        value: Optional[Any] = None,
        values: Optional[List[Any]] = None,
        regex_options: Optional[str] = None
    ) -> 'QueryFilter':
        """
        Agrega una condición de filtro

        Args:
            field_name: Nombre del campo
            operator: Operador de comparación
            kind: Tipo de dato del campo
            value: Valor para comparar (operadores simples)
            values: Lista de valores (operadores IN, NOT_IN, BETWEEN)
            regex_options: Opciones para REGEX

        Returns:
            Self para encadenamiento (fluent API)

        Example:
            query = QueryFilter()
            query.add_condition("email", Operator.EQ, FieldKind.STRING, value="user@example.com")
            query.add_condition("age", Operator.GTE, FieldKind.INTEGER, value=18)
        """
        condition = FilterCondition(
            field_name=field_name,
            operator=operator,
            kind=kind,
            value=value,
            values=values,
            regex_options=regex_options
        )
        self.conditions.append(condition)
        return self

    def set_logical_operator(self, operator: LogicalOperator) -> 'QueryFilter':
        """
        Establece el operador lógico para combinar condiciones

        Args:
            operator: Operador lógico (AND, OR, NOT)

        Returns:
            Self para encadenamiento

        Example:
            query = QueryFilter()
            query.set_logical_operator(LogicalOperator.OR)
            query.add_condition("role", Operator.EQ, FieldKind.STRING, value="admin")
            query.add_condition("role", Operator.EQ, FieldKind.STRING, value="moderator")
        """
        self.logical_operator = operator
        return self

    def set_pagination(self, limit: int, offset: int = 0) -> 'QueryFilter':
        """
        Establece paginación

        Args:
            limit: Número máximo de resultados
            offset: Número de resultados a saltar

        Returns:
            Self para encadenamiento

        Example:
            query = QueryFilter()
            query.set_pagination(limit=50, offset=0)  # Primera página
            query.set_pagination(limit=50, offset=50)  # Segunda página
        """
        self.limit = limit
        self.offset = offset
        return self

    def set_order(self, field_name: str, desc: bool = False) -> 'QueryFilter':
        """
        Establece ordenamiento

        Args:
            field_name: Campo por el cual ordenar
            desc: Si True, orden descendente; si False, ascendente

        Returns:
            Self para encadenamiento

        Example:
            query = QueryFilter()
            query.set_order("created_at", desc=True)  # Más recientes primero
        """
        self.order_by = field_name
        self.order_desc = desc
        return self

    def clear_conditions(self) -> 'QueryFilter':
        """
        Limpia todas las condiciones

        Returns:
            Self para encadenamiento
        """
        self.conditions = []
        return self

    def has_conditions(self) -> bool:
        """
        Verifica si hay condiciones definidas

        Returns:
            True si hay al menos una condición
        """
        return len(self.conditions) > 0
