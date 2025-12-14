"""Use Case para obter conversas"""
from typing import List
from uuid import UUID
from ...domain.entities.message import Message
from ...domain.repositories.message_repository import IMessageRepository


class GetConversationUseCase:
    def __init__(self, message_repository: IMessageRepository):
        self.message_repository = message_repository

    async def execute(
        self, user1_id: UUID, user2_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Message]:
        return await self.message_repository.get_conversation(user1_id, user2_id, skip, limit)
