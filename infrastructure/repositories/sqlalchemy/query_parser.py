"""
SQLAlchemyQueryParser - Convierte QueryFilter a queries SQLAlchemy

Traduce objetos QueryFilter del dominio a queries SQLAlchemy.
"""

from typing import Any, Type
from sqlalchemy import select, Select, and_, or_, not_
from sqlalchemy.orm import DeclarativeBase
from domain.query.query_filter import QueryFilter
from domain.query.operators import Operator, LogicalOperator
from domain.query.field_kind import FieldKind
from domain.query.filter_condition import FilterCondition


class SQLAlchemyQueryParser:
    """
    Parser que convierte QueryFilter a queries SQLAlchemy

    Traduce las condiciones de filtro, paginación y ordenamiento
    del dominio a queries SQLAlchemy.
    """

    def __init__(self, table_class: Type[DeclarativeBase]):
        """
        Args:
            table_class: Clase de tabla SQLAlchemy
        """
        self.table_class = table_class

    def build_query(self, query_filter: QueryFilter) -> Select:
        """
        Construye una query SQLAlchemy desde un QueryFilter

        Args:
            query_filter: Filtro de dominio

        Returns:
            Query SQLAlchemy
        """
        # Query base
        stmt = select(self.table_class)

        # Aplicar condiciones WHERE
        if query_filter.has_conditions():
            where_clause = self._build_where_clause(query_filter)
            stmt = stmt.where(where_clause)

        # Aplicar ordenamiento
        if query_filter.order_by:
            column = getattr(self.table_class, query_filter.order_by)
            if query_filter.order_desc:
                stmt = stmt.order_by(column.desc())
            else:
                stmt = stmt.order_by(column.asc())

        # Aplicar paginación
        if query_filter.limit is not None:
            stmt = stmt.limit(query_filter.limit)

        if query_filter.offset is not None:
            stmt = stmt.offset(query_filter.offset)

        return stmt

    def _build_where_clause(self, query_filter: QueryFilter) -> Any:
        """
        Construye la cláusula WHERE desde las condiciones

        Args:
            query_filter: Filtro de dominio

        Returns:
            Cláusula WHERE de SQLAlchemy
        """
        conditions = [
            self._build_condition(cond)
            for cond in query_filter.conditions
        ]

        if query_filter.logical_operator == LogicalOperator.AND:
            return and_(*conditions)
        elif query_filter.logical_operator == LogicalOperator.OR:
            return or_(*conditions)
        elif query_filter.logical_operator == LogicalOperator.NOT:
            return not_(and_(*conditions))

        return and_(*conditions)

    def _build_condition(self, condition: FilterCondition) -> Any:
        """
        Construye una condición individual

        Args:
            condition: Condición de filtro

        Returns:
            Condición SQLAlchemy
        """
        column = getattr(self.table_class, condition.field_name)
        value = self._cast_value(condition.value, condition.kind)

        # Operadores de comparación
        if condition.operator == Operator.EQ:
            return column == value
        elif condition.operator == Operator.NE:
            return column != value
        elif condition.operator == Operator.GT:
            return column > value
        elif condition.operator == Operator.GTE:
            return column >= value
        elif condition.operator == Operator.LT:
            return column < value
        elif condition.operator == Operator.LTE:
            return column <= value

        # Operadores de pertenencia
        elif condition.operator == Operator.IN:
            values = [self._cast_value(v, condition.kind) for v in condition.values]
            return column.in_(values)
        elif condition.operator == Operator.NOT_IN:
            values = [self._cast_value(v, condition.kind) for v in condition.values]
            return column.not_in(values)

        # Operadores de texto
        elif condition.operator == Operator.LIKE:
            return column.like(value)
        elif condition.operator == Operator.ILIKE:
            return column.ilike(value)
        elif condition.operator == Operator.REGEX:
            return column.regexp_match(value)

        # Operadores de nulidad
        elif condition.operator == Operator.IS_NULL:
            return column.is_(None)
        elif condition.operator == Operator.IS_NOT_NULL:
            return column.is_not(None)

        # Operador de rango
        elif condition.operator == Operator.BETWEEN:
            if len(condition.values) != 2:
                raise ValueError("BETWEEN operator requires exactly 2 values")
            val1 = self._cast_value(condition.values[0], condition.kind)
            val2 = self._cast_value(condition.values[1], condition.kind)
            return column.between(val1, val2)

        raise ValueError(f"Unsupported operator: {condition.operator}")

    def _cast_value(self, value: Any, kind: FieldKind) -> Any:
        """
        Convierte el valor al tipo correcto

        Args:
            value: Valor a convertir
            kind: Tipo de dato

        Returns:
            Valor convertido
        """
        if value is None:
            return None

        if kind == FieldKind.STRING:
            return str(value)
        elif kind == FieldKind.INTEGER:
            return int(value)
        elif kind == FieldKind.FLOAT:
            return float(value)
        elif kind == FieldKind.BOOLEAN:
            return bool(value)
        elif kind == FieldKind.UUID:
            from uuid import UUID
            if isinstance(value, UUID):
                return value
            return UUID(str(value))
        elif kind in [FieldKind.DATE, FieldKind.DATETIME]:
            return int(value)

        return value
