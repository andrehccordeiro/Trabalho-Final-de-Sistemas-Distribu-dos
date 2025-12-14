"""
Configuração do Banco de Dados - Camada de Infraestrutura
Configura a conexão com PostgreSQL usando SQLAlchemy async
"""
import os
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

# URL do banco de dados
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://chatuser:chatpass@localhost:5432/chatdb"
)

# Engine assíncrona
engine = create_async_engine(
    DATABASE_URL,
    echo=False,  # Mudar para True para debug SQL
    future=True,
    pool_pre_ping=True,
    pool_size=5,
    max_overflow=10
)

# Session factory
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency para obter uma sessão do banco de dados
    Usado pelo FastAPI para injeção de dependência
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()


async def init_db():
    """Inicializa o banco de dados (criar tabelas se necessário)"""
    from .models import Base
    
    async with engine.begin() as conn:
        # Em produção, use Alembic para migrations
        # await conn.run_sync(Base.metadata.create_all)
        pass


async def close_db():
    """Fecha a conexão com o banco de dados"""
    await engine.dispose()
