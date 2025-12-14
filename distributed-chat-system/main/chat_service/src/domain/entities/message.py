"""
Entidade Message - Camada de Domínio
Representa uma mensagem no sistema de chat
"""
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID
from typing import Optional


@dataclass
class Message:
    """
    Agregado: Message
    Representa uma mensagem trocada entre usuários
    """
    id: UUID
    sender_id: UUID
    receiver_id: UUID
    content: str
    message_type: str = "text"
    is_read: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.updated_at is None:
            self.updated_at = datetime.now()

    def mark_as_read(self) -> None:
        """Marca a mensagem como lida"""
        self.is_read = True
        self.updated_at = datetime.now()

    def to_dict(self) -> dict:
        """Converte a entidade para dicionário"""
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "content": self.content,
            "message_type": self.message_type,
            "is_read": self.is_read,
            "created_at": self.created_at,
            "updated_at": self.updated_at
        }
