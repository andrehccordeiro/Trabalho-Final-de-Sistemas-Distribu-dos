"""Controller do Chat"""
from typing import List
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.chat_models import MessageRequest, MessageResponse
from ...application.use_cases.send_message import SendMessageUseCase
from ...application.use_cases.get_conversation import GetConversationUseCase
from ...infrastructure.repositories.postgres_message_repository import PostgresMessageRepository


class ChatController:
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.message_repository = PostgresMessageRepository(db_session)

    async def send_message(self, sender_id: UUID, request: MessageRequest) -> MessageResponse:
        use_case = SendMessageUseCase(self.message_repository)
        message = await use_case.execute(
            sender_id=sender_id,
            receiver_id=request.receiver_id,
            content=request.content,
            message_type=request.message_type
        )
        return MessageResponse(**message.to_dict())

    async def get_conversation(
        self, user_id: UUID, other_user_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[MessageResponse]:
        use_case = GetConversationUseCase(self.message_repository)
        messages = await use_case.execute(user_id, other_user_id, skip, limit)
        return [MessageResponse(**msg.to_dict()) for msg in messages]
