"""
Auth Service - Serviço de Autenticação
Aplicação FastAPI principal
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from ..auth_service.src.infrastructure.database.connection import init_db, close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gerenciamento do ciclo de vida da aplicação"""
    # Startup
    print("🚀 Inicializando Auth Service...")
    await init_db()
    print("✅ Auth Service inicializado com sucesso!")
    
    yield
    
    # Shutdown
    print("🛑 Encerrando Auth Service...")
    await close_db()
    print("✅ Auth Service encerrado com sucesso!")


# Criar aplicação FastAPI
app = FastAPI(
    title="Auth Service",
    description="Serviço de Autenticação para Sistema de Chat Distribuído",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, especificar origens permitidas
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Importar e incluir rotas
from .routes.auth_routes import router as auth_router

app.include_router(auth_router)


@app.get("/", tags=["Root"])
async def root():
    """Endpoint raiz"""
    return {
        "service": "auth_service",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main.app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=True
    )
