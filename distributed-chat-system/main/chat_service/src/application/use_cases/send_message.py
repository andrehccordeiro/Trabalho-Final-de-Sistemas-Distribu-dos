"""Use Case para enviar mensagem"""
from uuid import uuid4, UUID
from datetime import datetime
from ...domain.entities.message import Message
from ...domain.repositories.message_repository import IMessageRepository


class SendMessageUseCase:
    def __init__(self, message_repository: IMessageRepository):
        self.message_repository = message_repository

    async def execute(
        self, sender_id: UUID, receiver_id: UUID, content: str, message_type: str = "text"
    ) -> Message:
        message = Message(
            id=uuid4(),
            sender_id=sender_id,
            receiver_id=receiver_id,
            content=content,
            message_type=message_type,
            is_read=False,
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        return await self.message_repository.create(message)
