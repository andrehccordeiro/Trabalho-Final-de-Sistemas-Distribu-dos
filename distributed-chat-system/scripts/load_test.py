#!/usr/bin/env python3
"""
Script de teste de concorrência/carga
Simula 10+ usuários simultâneos fazendo login e trocando mensagens
"""
import asyncio
import aiohttp
import time
from typing import List, Dict

AUTH_URL = "http://localhost:8001"
CHAT_URL = "http://localhost:8002"

# Usuários de teste
TEST_USERS = [
    {"username": f"user{i}", "email": f"user{i}@test.com", "password": "test123"}
    for i in range(1, 16)  # 15 usuários
]


class ChatUser:
    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password
        self.token = None
        self.user_id = None

    async def register(self, session: aiohttp.ClientSession):
        """Registra o usuário"""
        try:
            async with session.post(
                f"{AUTH_URL}/auth/register",
                json={
                    "username": self.username,
                    "email": self.email,
                    "password": self.password
                }
            ) as resp:
                if resp.status == 201:
                    data = await resp.json()
                    print(f"✅ {self.username} registrado")
                    return True
                elif resp.status == 400:
                    # Usuário já existe
                    return True
        except Exception as e:
            print(f"❌ Erro ao registrar {self.username}: {e}")
        return False

    async def login(self, session: aiohttp.ClientSession):
        """Faz login do usuário"""
        try:
            async with session.post(
                f"{AUTH_URL}/auth/login",
                json={"username": self.username, "password": self.password}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    self.token = data["access_token"]
                    self.user_id = data["user"]["id"]
                    print(f"✅ {self.username} autenticado")
                    return True
                else:
                    error = await resp.text()
                    print(f"❌ Erro ao autenticar {self.username}: {error}")
        except Exception as e:
            print(f"❌ Erro ao autenticar {self.username}: {e}")
        return False

    async def send_message(
        self, session: aiohttp.ClientSession, receiver_id: str, content: str
    ):
        """Envia uma mensagem"""
        try:
            async with session.post(
                f"{CHAT_URL}/messages",
                json={
                    "receiver_id": receiver_id,
                    "content": content,
                    "message_type": "text"
                },
                headers={"Authorization": f"Bearer {self.token}"}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    print(f"📨 {self.username} → mensagem enviada")
                    return True
                else:
                    error = await resp.text()
                    print(f"❌ Erro ao enviar mensagem: {error}")
        except Exception as e:
            print(f"❌ Erro ao enviar mensagem: {e}")
        return False


async def run_load_test():
    """Executa o teste de carga"""
    print("🚀 Iniciando teste de concorrência/carga...\n")
    print(f"📊 Testando com {len(TEST_USERS)} usuários simultâneos\n")

    start_time = time.time()

    async with aiohttp.ClientSession() as session:
        # Criar instâncias de usuários
        users = [ChatUser(**user_data) for user_data in TEST_USERS]

        # FASE 1: Registrar todos os usuários
        print("=" * 60)
        print("FASE 1: Registrando usuários")
        print("=" * 60)
        register_tasks = [user.register(session) for user in users]
        await asyncio.gather(*register_tasks)
        print()

        # FASE 2: Fazer login de todos os usuários
        print("=" * 60)
        print("FASE 2: Autenticando usuários")
        print("=" * 60)
        login_tasks = [user.login(session) for user in users]
        login_results = await asyncio.gather(*login_tasks)
        
        successful_logins = sum(login_results)
        print(f"\n✅ {successful_logins}/{len(users)} usuários autenticados\n")

        if successful_logins < 2:
            print("❌ Não há usuários suficientes para trocar mensagens")
            return

        # FASE 3: Trocar mensagens entre usuários
        print("=" * 60)
        print("FASE 3: Trocando mensagens")
        print("=" * 60)
        
        message_tasks = []
        authenticated_users = [u for u in users if u.token]
        
        # Cada usuário envia 3 mensagens para usuários diferentes
        for i, sender in enumerate(authenticated_users):
            for j in range(3):
                receiver = authenticated_users[(i + j + 1) % len(authenticated_users)]
                content = f"Mensagem {j+1} de {sender.username} para {receiver.username}"
                task = sender.send_message(session, receiver.user_id, content)
                message_tasks.append(task)

        message_results = await asyncio.gather(*message_tasks)
        successful_messages = sum(message_results)
        
        print(f"\n✅ {successful_messages}/{len(message_tasks)} mensagens enviadas\n")

    end_time = time.time()
    duration = end_time - start_time

    # RELATÓRIO FINAL
    print("=" * 60)
    print("RELATÓRIO FINAL")
    print("=" * 60)
    print(f"⏱️  Tempo total: {duration:.2f} segundos")
    print(f"👥 Usuários testados: {len(users)}")
    print(f"✅ Logins bem-sucedidos: {successful_logins}")
    print(f"📨 Mensagens enviadas: {successful_messages}")
    print(f"🚀 Taxa de sucesso: {(successful_messages/len(message_tasks)*100):.1f}%")
    print("=" * 60)

    # Verificar escalabilidade horizontal
    if successful_logins >= 10 and successful_messages > 20:
        print("\n✅ TESTE DE ESCALABILIDADE: PASSOU")
        print("   Sistema suporta 10+ usuários simultâneos com sucesso!")
    else:
        print("\n❌ TESTE DE ESCALABILIDADE: FALHOU")
        print("   Sistema não suportou carga adequadamente")


if __name__ == "__main__":
    try:
        asyncio.run(run_load_test())
    except KeyboardInterrupt:
        print("\n\n⚠️  Teste interrompido pelo usuário")
    except Exception as e:
        print(f"\n\n❌ Erro durante o teste: {e}")
