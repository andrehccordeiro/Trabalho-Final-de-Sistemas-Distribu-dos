"""
Entidade User - Camada de Domínio
Representa um usuário no sistema de chat
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional


@dataclass
class User:
    """
    Agregado raiz: User
    Representa um usuário no sistema com suas credenciais e informações
    """
    id: UUID
    username: str
    email: str
    password_hash: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool = True
    created_at: datetime = None
    updated_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()

    def deactivate(self) -> None:
        """Desativa o usuário"""
        self.is_active = False
        self.updated_at = datetime.now()

    def activate(self) -> None:
        """Ativa o usuário"""
        self.is_active = True
        self.updated_at = datetime.now()

    def update_profile(
        self,
        full_name: Optional[str] = None,
        avatar_url: Optional[str] = None
    ) -> None:
        """Atualiza o perfil do usuário"""
        if full_name is not None:
            self.full_name = full_name
        if avatar_url is not None:
            self.avatar_url = avatar_url
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        """Converte a entidade para dicionário"""
        return {
            "id": str(self.id),
            "username": self.username,
            "email": self.email,
            "full_name": self.full_name,
            "avatar_url": self.avatar_url,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
