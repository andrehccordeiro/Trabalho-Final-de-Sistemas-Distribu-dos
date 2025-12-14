"""
Interface de Repositório de Usuários - Camada de Domínio
Define o contrato que a camada de infraestrutura deve implementar
"""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.user import User


class IUserRepository(ABC):
    """Interface abstrata para o repositório de usuários"""

    @abstractmethod
    async def create(self, user: User) -> User:
        """Cria um novo usuário"""
        pass

    @abstractmethod
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca um usuário por ID"""
        pass

    @abstractmethod
    async def get_by_username(self, username: str) -> Optional[User]:
        """Busca um usuário por username"""
        pass

    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        """Busca um usuário por email"""
        pass

    @abstractmethod
    async def update(self, user: User) -> User:
        """Atualiza um usuário"""
        pass

    @abstractmethod
    async def delete(self, user_id: UUID) -> bool:
        """Deleta um usuário"""
        pass

    @abstractmethod
    async def list_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        """Lista todos os usuários"""
        pass

    @abstractmethod
    async def exists_username(self, username: str) -> bool:
        """Verifica se um username já existe"""
        pass

    @abstractmethod
    async def exists_email(self, email: str) -> bool:
        """Verifica se um email já existe"""
        pass

    @abstractmethod
    async def get_all_active(self) -> list[User]:
        """Lista todos os usuários ativos"""
        pass

