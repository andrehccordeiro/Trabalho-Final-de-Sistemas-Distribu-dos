#!/usr/bin/env python3
"""
Script para gerar todos os arquivos restantes do sistema de chat distribuído
"""
import os
from pathlib import Path

BASE_DIR = Path("/home/claude/distributed-chat-system")

# Definir todos os arquivos a serem criados
FILES = {
    # Chat Service - Domain
    "main/chat_service/src/domain/__init__.py": "",
    "main/chat_service/src/domain/entities/__init__.py": "",
    "main/chat_service/src/domain/repositories/__init__.py": "",
    
    "main/chat_service/src/domain/repositories/message_repository.py": '''"""Interface abstrata do repositório de mensagens"""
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
''',

    # Chat Service - Application
    "main/chat_service/src/application/__init__.py": "",
    "main/chat_service/src/application/use_cases/__init__.py": "",
    "main/chat_service/src/application/services/__init__.py": "",
    
    "main/chat_service/src/application/use_cases/send_message.py": '''"""Use Case para enviar mensagem"""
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
''',

    "main/chat_service/src/application/use_cases/get_conversation.py": '''"""Use Case para obter conversas"""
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
''',

    # Chat Service - Infrastructure
    "main/chat_service/src/infrastructure/__init__.py": "",
    "main/chat_service/src/infrastructure/database/__init__.py": "",
    "main/chat_service/src/infrastructure/repositories/__init__.py": "",
    "main/chat_service/src/infrastructure/services/__init__.py": "",
    
    "main/chat_service/src/infrastructure/database/models.py": '''"""Modelos SQLAlchemy para mensagens"""
from datetime import datetime
from uuid import uuid4
from sqlalchemy import Column, String, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class MessageModel(Base):
    __tablename__ = "messages"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    sender_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    receiver_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    content = Column(Text, nullable=False)
    message_type = Column(String(20), default="text")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
''',

    "main/chat_service/src/infrastructure/database/connection.py": '''"""Configuração do banco de dados"""
import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://chatuser:chatpass@localhost:5432/chatdb")

engine = create_async_engine(DATABASE_URL, echo=False, future=True, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    pass


async def close_db():
    await engine.dispose()
''',

    "main/chat_service/src/infrastructure/repositories/postgres_message_repository.py": '''"""Implementação do repositório de mensagens"""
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
''',

    "main/chat_service/src/infrastructure/services/websocket_manager.py": '''"""Gerenciador de conexões WebSocket"""
from typing import Dict, Set
from uuid import UUID
from fastapi import WebSocket


class WebSocketManager:
    def __init__(self):
        # Mapeia user_id -> Set de WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: UUID):
        await websocket.accept()
        user_id_str = str(user_id)
        if user_id_str not in self.active_connections:
            self.active_connections[user_id_str] = set()
        self.active_connections[user_id_str].add(websocket)

    def disconnect(self, websocket: WebSocket, user_id: UUID):
        user_id_str = str(user_id)
        if user_id_str in self.active_connections:
            self.active_connections[user_id_str].discard(websocket)
            if not self.active_connections[user_id_str]:
                del self.active_connections[user_id_str]

    async def send_personal_message(self, message: dict, user_id: UUID):
        user_id_str = str(user_id)
        if user_id_str in self.active_connections:
            for connection in self.active_connections[user_id_str]:
                await connection.send_json(message)

    def is_user_online(self, user_id: UUID) -> bool:
        return str(user_id) in self.active_connections


# Instância global
ws_manager = WebSocketManager()
''',

    # Chat Service - Presentation
    "main/chat_service/src/presentation/__init__.py": "",
    "main/chat_service/src/presentation/models/__init__.py": "",
    "main/chat_service/src/presentation/adapters/__init__.py": "",
    "main/chat_service/src/presentation/controllers/__init__.py": "",
    
    "main/chat_service/src/presentation/models/chat_models.py": '''"""Modelos Pydantic do Chat Service"""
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


class ConversationRequest(BaseModel):
    other_user_id: UUID
    skip: int = 0
    limit: int = 50


class WebSocketMessage(BaseModel):
    type: str  # "message", "typing", "read"
    data: dict
''',

    "main/chat_service/src/presentation/controllers/chat_controller.py": '''"""Controller do Chat"""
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
''',

    # Main application files
    "main/app/chat_main.py": '''"""Chat Service - Aplicação FastAPI principal"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from ..chat_service.src.infrastructure.database.connection import init_db, close_db, get_db
from ..chat_service.src.infrastructure.services.websocket_manager import ws_manager
from ..chat_service.src.presentation.controllers.chat_controller import ChatController
from ..chat_service.src.presentation.models.chat_models import MessageRequest, MessageResponse

# Importar serviço de token para autenticação
import os
import httpx
from jose import jwt, JWTError


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Inicializando Chat Service...")
    await init_db()
    print("✅ Chat Service inicializado!")
    yield
    print("🛑 Encerrando Chat Service...")
    await close_db()
    print("✅ Chat Service encerrado!")


app = FastAPI(
    title="Chat Service",
    description="Serviço de Chat em Tempo Real",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

security = HTTPBearer()


def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> dict:
    """Verifica o token JWT"""
    try:
        secret = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
        algorithm = os.getenv("JWT_ALGORITHM", "HS256")
        payload = jwt.decode(credentials.credentials, secret, algorithms=[algorithm])
        return payload
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token inválido")


@app.get("/")
async def root():
    return {"service": "chat_service", "status": "running", "version": "1.0.0"}


@app.post("/messages", response_model=MessageResponse)
async def send_message(
    request: MessageRequest,
    token_data: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Enviar mensagem"""
    sender_id = UUID(token_data["sub"])
    controller = ChatController(db)
    message = await controller.send_message(sender_id, request)
    
    # Notificar via WebSocket se o destinatário estiver online
    await ws_manager.send_personal_message(
        {"type": "new_message", "data": message.model_dump(mode='json')},
        request.receiver_id
    )
    
    return message


@app.get("/conversations/{other_user_id}", response_model=list[MessageResponse])
async def get_conversation(
    other_user_id: UUID,
    skip: int = 0,
    limit: int = 50,
    token_data: dict = Depends(verify_token),
    db: AsyncSession = Depends(get_db)
):
    """Obter histórico de conversa"""
    user_id = UUID(token_data["sub"])
    controller = ChatController(db)
    return await controller.get_conversation(user_id, other_user_id, skip, limit)


@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: UUID):
    """WebSocket para chat em tempo real"""
    await ws_manager.connect(websocket, user_id)
    try:
        while True:
            data = await websocket.receive_json()
            # Processar mensagem recebida
            if data.get("type") == "ping":
                await websocket.send_json({"type": "pong"})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket, user_id)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "chat_service"}
''',
}

# Criar todos os arquivos
for filepath, content in FILES.items():
    full_path = BASE_DIR / filepath
    full_path.parent.mkdir(parents=True, exist_ok=True)
    with open(full_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Criado: {filepath}")

print("\n🎉 Todos os arquivos foram criados com sucesso!")
