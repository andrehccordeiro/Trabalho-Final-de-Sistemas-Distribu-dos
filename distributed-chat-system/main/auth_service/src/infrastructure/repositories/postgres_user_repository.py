"""
Implementação do Repositório de Usuários - Camada de Infraestrutura
Implementa a interface IUserRepository usando PostgreSQL com SQLAlchemy
"""
from typing import Optional
from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities.user import User
from ...domain.repositories.user_repository import IUserRepository
from ..database.models import UserModel


class PostgresUserRepository(IUserRepository):
    """Implementação do repositório de usuários com PostgreSQL"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user: User) -> User:
        """Cria um novo usuário no banco de dados"""
        user_model = UserModel(
            id=user.id,
            username=user.username,
            email=user.email,
            password_hash=user.password_hash,
            full_name=user.full_name,
            avatar_url=user.avatar_url,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        
        self.session.add(user_model)
        await self.session.commit()
        await self.session.refresh(user_model)
        
        return self._to_entity(user_model)

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Busca um usuário por ID"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            return None
        
        return self._to_entity(user_model)

    async def get_by_username(self, username: str) -> Optional[User]:
        """Busca um usuário por username"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            return None
        
        return self._to_entity(user_model)

    async def get_by_email(self, email: str) -> Optional[User]:
        """Busca um usuário por email"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            return None
        
        return self._to_entity(user_model)

    async def update(self, user: User) -> User:
        """Atualiza um usuário"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user.id)
        )
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            raise ValueError(f"Usuário com ID {user.id} não encontrado")
        
        user_model.username = user.username
        user_model.email = user.email
        user_model.password_hash = user.password_hash
        user_model.full_name = user.full_name
        user_model.avatar_url = user.avatar_url
        user_model.is_active = user.is_active
        user_model.updated_at = user.updated_at
        
        await self.session.commit()
        await self.session.refresh(user_model)
        
        return self._to_entity(user_model)

    async def delete(self, user_id: UUID) -> bool:
        """Deleta um usuário"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        user_model = result.scalar_one_or_none()
        
        if user_model is None:
            return False
        
        await self.session.delete(user_model)
        await self.session.commit()
        
        return True

    async def list_all(self, skip: int = 0, limit: int = 100) -> list[User]:
        """Lista todos os usuários"""
        result = await self.session.execute(
            select(UserModel).offset(skip).limit(limit)
        )
        user_models = result.scalars().all()
        
        return [self._to_entity(model) for model in user_models]

    async def exists_username(self, username: str) -> bool:
        """Verifica se um username já existe"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.username == username)
        )
        return result.scalar_one_or_none() is not None

    async def exists_email(self, email: str) -> bool:
        """Verifica se um email já existe"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        return result.scalar_one_or_none() is not None

    async def get_all_active(self) -> list[User]:
        """Lista todos os usuários ativos"""
        result = await self.session.execute(
            select(UserModel).where(UserModel.is_active == True).order_by(UserModel.username)
        )
        user_models = result.scalars().all()
        return [self._to_entity(model) for model in user_models]

    @staticmethod
    def _to_entity(model: UserModel) -> User:
        """Converte um modelo do banco para entidade de domínio"""
        return User(
            id=model.id,
            username=model.username,
            email=model.email,
            password_hash=model.password_hash,
            full_name=model.full_name,
            avatar_url=model.avatar_url,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
