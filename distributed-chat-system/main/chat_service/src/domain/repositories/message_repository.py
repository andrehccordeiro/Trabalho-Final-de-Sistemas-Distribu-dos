"""Interface abstrata do repositório de mensagens"""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID
from ..entities.message import Message


class IMessageRepository(ABC):
    @abstractmethod
    async def create(self, message: Message) -> Message:
        pass

    @abstractmethod
    async def get_by_id(self, message_id: UUID) -> Optional[Message]:
        pass

    @abstractmethod
    async def get_conversation(
        self, user1_id: UUID, user2_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Message]:
        pass

    @abstractmethod
    async def mark_as_read(self, message_id: UUID) -> bool:
        pass
