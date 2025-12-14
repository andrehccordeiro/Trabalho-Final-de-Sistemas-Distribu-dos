"""Implementação do repositório de mensagens"""
from typing import List, Optional
from uuid import UUID
from sqlalchemy import select, or_, and_
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities.message import Message
from ...domain.repositories.message_repository import IMessageRepository
from ..database.models import MessageModel


class PostgresMessageRepository(IMessageRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, message: Message) -> Message:
        message_model = MessageModel(
            id=message.id,
            sender_id=message.sender_id,
            receiver_id=message.receiver_id,
            content=message.content,
            message_type=message.message_type,
            is_read=message.is_read,
            created_at=message.created_at,
            updated_at=message.updated_at
        )
        self.session.add(message_model)
        await self.session.commit()
        await self.session.refresh(message_model)
        return self._to_entity(message_model)

    async def get_by_id(self, message_id: UUID) -> Optional[Message]:
        result = await self.session.execute(
            select(MessageModel).where(MessageModel.id == message_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_conversation(
        self, user1_id: UUID, user2_id: UUID, skip: int = 0, limit: int = 50
    ) -> List[Message]:
        result = await self.session.execute(
            select(MessageModel)
            .where(
                or_(
                    and_(MessageModel.sender_id == user1_id, MessageModel.receiver_id == user2_id),
                    and_(MessageModel.sender_id == user2_id, MessageModel.receiver_id == user1_id)
                )
            )
            .order_by(MessageModel.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        models = result.scalars().all()
        return [self._to_entity(model) for model in models]

    async def mark_as_read(self, message_id: UUID) -> bool:
        result = await self.session.execute(
            select(MessageModel).where(MessageModel.id == message_id)
        )
        model = result.scalar_one_or_none()
        if model:
            model.is_read = True
            await self.session.commit()
            return True
        return False

    @staticmethod
    def _to_entity(model: MessageModel) -> Message:
        return Message(
            id=model.id,
            sender_id=model.sender_id,
            receiver_id=model.receiver_id,
            content=model.content,
            message_type=model.message_type,
            is_read=model.is_read,
            created_at=model.created_at,
            updated_at=model.updated_at
        )
