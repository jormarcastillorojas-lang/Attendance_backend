"""
SQLAlchemyRepository - Implementación genérica del repositorio con SQLAlchemy

Implementa la interfaz Repository usando SQLAlchemy async.
"""

from typing import TypeVar, Generic, Type, List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func
from domain.repositories.repository import Repository
from domain.entities.entity import Entity
from domain.query.query_filter import QueryFilter
from domain.exceptions import EntityNotFoundError, DuplicateEntityError
from infrastructure.repositories.sqlalchemy.query_parser import SQLAlchemyQueryParser
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase

T = TypeVar('T', bound=Entity)
M = TypeVar('M', bound=DeclarativeBase)


class SQLAlchemyRepository(Repository[T], Generic[T, M]):
    """
    Repositorio genérico usando SQLAlchemy

    Implementa todas las operaciones CRUD usando SQLAlchemy async.

    Type parameters:
        T: Tipo de entidad de dominio
        M: Tipo de modelo SQLAlchemy (tabla)
    """

    def __init__(
        self,
        session: AsyncSession,
        entity_class: Type[T],
        table_class: Type[M]
    ):
        """
        Args:
            session: Sesión async de SQLAlchemy
            entity_class: Clase de entidad de dominio
            table_class: Clase de tabla SQLAlchemy
        """
        self.session = session
        self.entity_class = entity_class
        self.table_class = table_class
        self.query_parser = SQLAlchemyQueryParser(table_class)

    async def create(self, entity: T) -> T:
        """
        Crea una nueva entidad en la base de datos

        Args:
            entity: Entidad a crear

        Returns:
            Entidad creada

        Raises:
            DuplicateEntityError: Si viola restricción de unicidad
        """
        # Preparar entidad para creación (setea campos de auditoría automáticamente)
        entity.prepare_for_create()
        
        # Convertir entidad a dict
        entity_dict = entity.to_dict()

        # Crear instancia de tabla
        table_instance = self.table_class(**entity_dict)

        # Agregar a la sesión
        self.session.add(table_instance)

        try:
            await self.session.flush()
            await self.session.commit()
        except IntegrityError as e:
            await self.session.rollback()
            raise DuplicateEntityError(
                entity_name=self.entity_class.__name__,
                field="unknown",
                value="unknown"
            ) from e
        except Exception:
            await self.session.rollback()
            raise

        # Convertir de vuelta a entidad
        result_dict = {
            column.name: getattr(table_instance, column.name)
            for column in self.table_class.__table__.columns
        }

        return self.entity_class.from_dict(result_dict)

    async def read(self, query: QueryFilter) -> List[T]:
        """
        Lee entidades que cumplan con el filtro

        Args:
            query: Filtro de búsqueda

        Returns:
            Lista de entidades (vacía si no hay coincidencias)
        """
        # Construir query SQLAlchemy
        stmt = self.query_parser.build_query(query)

        # Ejecutar query
        result = await self.session.execute(stmt)
        rows = result.scalars().all()

        # Convertir a entidades
        entities = []
        for row in rows:
            row_dict = {
                column.name: getattr(row, column.name)
                for column in self.table_class.__table__.columns
            }
            entities.append(self.entity_class.from_dict(row_dict))

        return entities

    async def update(self, query: QueryFilter, entity: T) -> T:
        """
        Actualiza UNA entidad que cumpla con el filtro

        Args:
            query: Filtro para encontrar la entidad
            entity: Entidad con los nuevos valores

        Returns:
            Entidad actualizada

        Raises:
            EntityNotFoundError: Si no se encuentra la entidad
        """
        # Primero buscar la entidad
        entities = await self.read(query)

        if not entities:
            raise EntityNotFoundError(entity_name=self.entity_class.__name__)

        if len(entities) > 1:
            raise ValueError("Update query matched multiple entities")

        # Preparar entidad para actualización (setea campos de auditoría automáticamente)
        entity.prepare_for_update()
        
        # Convertir entidad a dict
        entity_dict = entity.to_dict()

        update_stmt = (
            update(self.table_class)
            .where(self.table_class.id == entities[0].id)
            .values(**entity_dict)
        )

        try:
            await self.session.execute(update_stmt)
            await self.session.flush()
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

        # Retornar entidad actualizada
        return entity

    async def delete(self, query: QueryFilter) -> int:
        """
        Elimina entidades que cumplan con el filtro

        Args:
            query: Filtro para encontrar entidades

        Returns:
            Número de entidades eliminadas
        """
        # Construir query de eliminación
        stmt = self.query_parser.build_query(query)

        # Obtener IDs a eliminar
        result = await self.session.execute(stmt)
        rows = result.scalars().all()
        ids_to_delete = [row.id for row in rows]

        if not ids_to_delete:
            return 0

        # Eliminar
        delete_stmt = delete(self.table_class).where(
            self.table_class.id.in_(ids_to_delete)
        )

        try:
            result = await self.session.execute(delete_stmt)
            await self.session.flush()
            await self.session.commit()
        except Exception:
            await self.session.rollback()
            raise

        return result.rowcount

    async def count(self, query: Optional[QueryFilter] = None) -> int:
        """
        Cuenta entidades que cumplan con el filtro

        Args:
            query: Filtro opcional

        Returns:
            Número de entidades
        """
        if query is None:
            # Contar todas
            stmt = select(func.count()).select_from(self.table_class)
        else:
            # Construir query con filtro
            base_stmt = self.query_parser.build_query(query)
            stmt = select(func.count()).select_from(base_stmt.subquery())

        result = await self.session.execute(stmt)
        return result.scalar_one()
