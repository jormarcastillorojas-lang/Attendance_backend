"""
Auth Service - Servicio de autenticación

Maneja la lógica de autenticación de usuarios.
"""

import bcrypt

from domain.query.field_kind import FieldKind
from domain.query.operators import Operator
from domain.query.query_filter import QueryFilter
from domain.repositories.repository import Repository
from models.session import Session
from models.user import User
from services.auth.auth_input import LoginInput, LogoutInput
from services.auth.session_manager import SessionManager


class AuthService:
    """
    Servicio de autenticación
    
    Attributes:
        user_repository: Repositorio de usuarios
        session_manager: Gestor de sesiones
    """
    
    def __init__(
        self, 
        user_repository: Repository[User],
        session_manager: SessionManager
    ):
        self.user_repository = user_repository
        self.session_manager = session_manager
    
    async def login(self, input_data: LoginInput) -> Session:
        """
        Autentica usuario y crea sesión
        
        Args:
            input_data: Credenciales de login
            
        Returns:
            Sesión creada
            
        Raises:
            Exception: Si las credenciales son inválidas
        """
        # Buscar usuario por email
        query = QueryFilter()
        query.add_condition("email", Operator.EQ, FieldKind.STRING, value=input_data.email)
        
        users = await self.user_repository.read(query)
        if not users:
            raise Exception("Credenciales inválidas")
        
        user = users[0]
        
        # Verificar contraseña
        if not self._verify_password(input_data.password, user.password):
            raise Exception("Credenciales inválidas")
        
        # Crear sesión
        session = await self.session_manager.create_session(user_id=user.id)
        return session
    
    async def logout(self, input_data: LogoutInput, session_token: str) -> bool:
        """
        Cierra sesión eliminándola
        
        Args:
            input_data: Input de logout (vacío, para consistencia)
            session_token: Token de sesión obtenido de la cookie
            
        Returns:
            True si se cerró la sesión, False si no existía
        """
        session = await self.session_manager.get_session_by_token(session_token)
        if not session:
            return False
        
        return await self.session_manager.delete_session(session.id)
    
    async def get_current_user(self, session_token: str) -> User:
        """
        Obtiene usuario actual desde sesión
        
        Args:
            session_token: Token de sesión
            
        Returns:
            Usuario autenticado
            
        Raises:
            Exception: Si la sesión es inválida o el usuario no existe
        """
        session = await self.session_manager.get_session_by_token(session_token)
        if not session:
            raise Exception("Sesión inválida")
        
        # Refrescar actividad de sesión
        await self.session_manager.refresh_session(session.id)
        
        # Obtener usuario
        query = QueryFilter()
        query.add_condition("id", Operator.EQ, FieldKind.UUID, value=session.user_id)
        users = await self.user_repository.read(query)
        
        if not users:
            raise Exception("Usuario no encontrado")
        
        return users[0]
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica contraseña con bcrypt
        
        Args:
            plain_password: Contraseña en texto plano
            hashed_password: Hash bcrypt almacenado
            
        Returns:
            True si la contraseña es correcta
        """
        return bcrypt.checkpw(
            plain_password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
