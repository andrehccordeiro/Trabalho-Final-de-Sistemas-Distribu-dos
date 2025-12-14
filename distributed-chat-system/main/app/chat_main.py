"""Chat Service - Aplicação FastAPI principal"""
import logging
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

logger = logging.getLogger(__name__)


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
    
    # Preparar mensagem para WebSocket
    ws_message = {"type": "new_message", "data": message.model_dump(mode='json')}

    # Notificar via WebSocket o destinatário
    await ws_manager.send_personal_message(ws_message, request.receiver_id)

    # Também notificar o remetente (para sincronizar outras abas/dispositivos)
    await ws_manager.send_personal_message(ws_message, sender_id)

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
            message_type = data.get("type")

            try:
                # Processar diferentes tipos de mensagem
                if message_type == "ping":
                    await websocket.send_json({"type": "pong"})
                elif message_type == "typing":
                    # Notificar o destinatário que o usuário está digitando
                    target_user_id = data.get("target_user_id")
                    if target_user_id:
                        await ws_manager.send_typing_notification(
                            from_user_id=user_id,
                            to_user_id=UUID(target_user_id)
                        )
            except Exception as e:
                # Erro ao processar a mensagem (não a conexão)
                logger.warning(f"Error processing message from {user_id}: {e}")
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for user {user_id}")
    except Exception as e:
        logger.error(f"WebSocket error for user {user_id}: {e}")
    finally:
        ws_manager.disconnect(websocket, user_id)


@app.get("/users/online")
async def get_online_users(token_data: dict = Depends(verify_token)):
    """Retorna lista de usuários online"""
    return {"online_users": ws_manager.get_online_users()}


@app.get("/users/{user_id}/status")
async def get_user_status(user_id: UUID, token_data: dict = Depends(verify_token)):
    """Verifica se um usuário está online"""
    return {"user_id": str(user_id), "online": ws_manager.is_user_online(user_id)}


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "chat_service",
        "active_connections": ws_manager.get_connection_count()
    }
