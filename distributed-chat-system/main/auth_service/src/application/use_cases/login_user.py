"""
Use Case: Login User - Camada de Aplicação
Orquestra o processo de autenticação de um usuário
"""
from typing import Dict

from ...domain.repositories.user_repository import IUserRepository
from ...application.services.password_service import IPasswordService
from ...application.services.token_service import ITokenService


class LoginUserUseCase:
    """Use Case para autenticar um usuário"""

    def __init__(
        self,
        user_repository: IUserRepository,
        password_service: IPasswordService,
        token_service: ITokenService
    ):
        self.user_repository = user_repository
        self.password_service = password_service
        self.token_service = token_service

    async def execute(self, username: str, password: str) -> Dict[str, str]:
        """
        Executa o login de um usuário
        
        Args:
            username: Nome de usuário ou email
            password: Senha do usuário
            
        Returns:
            Dict contendo access_token e token_type
            
        Raises:
            ValueError: Se credenciais forem inválidas
        """
        # Buscar usuário (pode ser username ou email)
        user = await self.user_repository.get_by_username(username)
        
        if user is None:
            # Tentar por email
            user = await self.user_repository.get_by_email(username)

        if user is None:
            raise ValueError("Credenciais inválidas")

        # Verificar se usuário está ativo
        if not user.is_active:
            raise ValueError("Usuário inativo")

        # Verificar senha
        if not self.password_service.verify_password(password, user.password_hash):
            raise ValueError("Credenciais inválidas")

        # Gerar token JWT
        access_token = self.token_service.create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )

        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": user.to_dict()
        }
