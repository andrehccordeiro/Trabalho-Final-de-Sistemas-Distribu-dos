"""
Use Case: Register User - Camada de Aplicação
Orquestra o processo de registro de um novo usuário
"""
from uuid import uuid4
from datetime import datetime
from typing import Optional

from ...domain.entities.user import User
from ...domain.value_objects.credentials import Email, Username, Password
from ...domain.repositories.user_repository import IUserRepository
from ...application.services.password_service import IPasswordService


class RegisterUserUseCase:
    """Use Case para registrar um novo usuário"""

    def __init__(
        self,
        user_repository: IUserRepository,
        password_service: IPasswordService
    ):
        self.user_repository = user_repository
        self.password_service = password_service

    async def execute(
        self,
        username: str,
        email: str,
        password: str,
        full_name: Optional[str] = None,
        avatar_url: Optional[str] = None
    ) -> User:
        """
        Executa o registro de um novo usuário
        
        Args:
            username: Nome de usuário único
            email: Email único
            password: Senha do usuário
            full_name: Nome completo (opcional)
            avatar_url: URL do avatar (opcional)
            
        Returns:
            User: Usuário criado
            
        Raises:
            ValueError: Se username ou email já existirem ou forem inválidos
        """
        # Validar value objects
        username_vo = Username(value=username)
        email_vo = Email(value=email)
        password_vo = Password(value=password)

        # Verificar se usuário já existe
        if await self.user_repository.exists_username(str(username_vo)):
            raise ValueError(f"Username '{username}' já está em uso")

        if await self.user_repository.exists_email(str(email_vo)):
            raise ValueError(f"Email '{email}' já está em uso")

        # Hash da senha
        password_hash = self.password_service.hash_password(str(password_vo))

        # Criar entidade User
        user = User(
            id=uuid4(),
            username=str(username_vo),
            email=str(email_vo),
            password_hash=password_hash,
            full_name=full_name,
            avatar_url=avatar_url,
            is_active=True,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )

        # Persistir
        created_user = await self.user_repository.create(user)

        return created_user
