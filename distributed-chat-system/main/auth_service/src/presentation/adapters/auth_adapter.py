"""
Auth Adapter - Camada de Apresentação
Interface abstrata que define os métodos que os controllers devem implementar
"""
from abc import ABC, abstractmethod
from ..models.auth_models import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    HealthCheckResponse
)


class AuthAdapter(ABC):
    """Interface abstrata para operações de autenticação"""

    @abstractmethod
    async def register(self, request: UserRegisterRequest) -> UserResponse:
        """
        Registra um novo usuário
        
        Args:
            request: Dados para registro do usuário
            
        Returns:
            UserResponse: Dados do usuário criado
        """
        pass

    @abstractmethod
    async def login(self, request: UserLoginRequest) -> TokenResponse:
        """
        Autentica um usuário
        
        Args:
            request: Credenciais de login
            
        Returns:
            TokenResponse: Token JWT e dados do usuário
        """
        pass

    @abstractmethod
    async def get_current_user(self, token: str) -> UserResponse:
        """
        Obtém o usuário atual baseado no token JWT
        
        Args:
            token: Token JWT de autenticação
            
        Returns:
            UserResponse: Dados do usuário autenticado
        """
        pass

    @abstractmethod
    async def health_check(self) -> HealthCheckResponse:
        """
        Verifica a saúde do serviço
        
        Returns:
            HealthCheckResponse: Status do serviço
        """
        pass
