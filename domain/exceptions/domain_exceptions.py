"""
Domain Exceptions - Excepciones de la capa de dominio

Define las excepciones que pueden lanzarse en la capa de dominio.
"""


class DomainException(Exception):
    """
    Excepción base para todas las excepciones de dominio

    Todas las excepciones específicas de dominio deben heredar de esta clase.
    """

    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)


class EntityNotFoundError(DomainException):
    """
    Excepción lanzada cuando no se encuentra una entidad

    Se usa cuando se intenta acceder a una entidad que no existe.
    """

    def __init__(self, entity_name: str):
        """
        Args:
            entity_name: Nombre de la entidad que no se encontró
        """
        self.entity_name = entity_name
        message = f"{entity_name} not found"
        super().__init__(message)


class DuplicateEntityError(DomainException):
    """
    Excepción lanzada cuando se intenta crear una entidad duplicada

    Se usa cuando se viola una restricción de unicidad.
    """

    def __init__(self, entity_name: str, field: str, value: str):
        """
        Args:
            entity_name: Nombre de la entidad
            field: Campo que viola la restricción de unicidad
            value: Valor duplicado
        """
        self.entity_name = entity_name
        self.field = field
        self.value = value
        message = f"{entity_name} with {field}='{value}' already exists"
        super().__init__(message)


class ValidationError(DomainException):
    """
    Excepción lanzada cuando falla la validación de una entidad

    Se usa cuando los datos de una entidad no cumplen con las reglas de validación.
    """

    def __init__(self, message: str):
        """
        Args:
            message: Mensaje descriptivo del error de validación
        """
        super().__init__(message)
