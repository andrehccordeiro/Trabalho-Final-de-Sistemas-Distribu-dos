"""Modelos Pydantic do Chat Service"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class MessageRequest(BaseModel):
    receiver_id: UUID
    content: str
    message_type: str = "text"


class MessageResponse(BaseModel):
    id: UUID
    sender_id: UUID
    receiver_id: UUID
    content: str
    message_type: str
    is_read: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ConversationRequest(BaseModel):
    other_user_id: UUID
    skip: int = 0
    limit: int = 50


class WebSocketMessage(BaseModel):
    type: str  # "message", "typing", "read"
    data: dict
