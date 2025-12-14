"""Gerenciador de conexões WebSocket"""
import logging
from typing import Dict, Set, List
from uuid import UUID
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class WebSocketManager:
    """
    Gerenciador de conexões WebSocket para comunicação em tempo real.
    Suporta múltiplas conexões por usuário (múltiplos dispositivos).
    """

    def __init__(self):
        # Mapeia user_id -> Set de WebSocket connections
        self.active_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: UUID) -> None:
        """Aceita e registra uma nova conexão WebSocket."""
        await websocket.accept()
        user_id_str = str(user_id)
        if user_id_str not in self.active_connections:
            self.active_connections[user_id_str] = set()
        self.active_connections[user_id_str].add(websocket)
        logger.info(f"User {user_id_str} connected. Total connections: {self.get_connection_count()}")

    def disconnect(self, websocket: WebSocket, user_id: UUID) -> None:
        """Remove uma conexão WebSocket."""
        user_id_str = str(user_id)
        if user_id_str in self.active_connections:
            self.active_connections[user_id_str].discard(websocket)
            if not self.active_connections[user_id_str]:
                del self.active_connections[user_id_str]
        logger.info(f"User {user_id_str} disconnected. Total connections: {self.get_connection_count()}")

    async def send_personal_message(self, message: dict, user_id: UUID) -> None:
        """Envia uma mensagem para todas as conexões de um usuário específico."""
        user_id_str = str(user_id)
        if user_id_str in self.active_connections:
            dead_connections = set()
            for connection in self.active_connections[user_id_str]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.warning(f"Failed to send message to {user_id_str}: {e}")
                    dead_connections.add(connection)

            # Remove conexões mortas
            for dead in dead_connections:
                self.active_connections[user_id_str].discard(dead)

    async def send_typing_notification(self, from_user_id: UUID, to_user_id: UUID) -> None:
        """Envia notificação de digitação para o usuário alvo."""
        message = {
            "type": "typing",
            "user_id": str(from_user_id)
        }
        await self.send_personal_message(message, to_user_id)

    async def broadcast_to_users(self, message: dict, user_ids: List[UUID]) -> None:
        """Envia uma mensagem para múltiplos usuários."""
        for user_id in user_ids:
            await self.send_personal_message(message, user_id)

    def is_user_online(self, user_id: UUID) -> bool:
        """Verifica se um usuário tem conexões ativas."""
        return str(user_id) in self.active_connections

    def get_online_users(self) -> List[str]:
        """Retorna lista de IDs de usuários online."""
        return list(self.active_connections.keys())

    def get_connection_count(self) -> int:
        """Retorna o número total de conexões ativas."""
        return sum(len(conns) for conns in self.active_connections.values())


# Instância global
ws_manager = WebSocketManager()
