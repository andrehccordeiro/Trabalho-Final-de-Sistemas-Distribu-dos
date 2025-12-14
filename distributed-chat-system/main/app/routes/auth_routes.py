"""
Rotas de Autenticação
Define os endpoints da API de autenticação
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from ...auth_service.src.infrastructure.database.connection import get_db
from ...auth_service.src.presentation.controllers.auth_controller import AuthController
from ...auth_service.src.presentation.models.auth_models import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    ErrorResponse,
    HealthCheckResponse
)

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


def get_auth_controller(db: AsyncSession = Depends(get_db)) -> AuthController:
    """Dependency para obter o controller de autenticação"""
    return AuthController(db)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    responses={
        400: {"model": ErrorResponse, "description": "Dados inválidos"},
        409: {"model": ErrorResponse, "description": "Username ou email já existe"}
    },
    summary="Registrar novo usuário",
    description="Cria uma nova conta de usuário no sistema"
)
async def register(
    request: UserRegisterRequest,
    controller: AuthController = Depends(get_auth_controller)
):
    """Endpoint para registro de novo usuário"""
    try:
        return await controller.register(request)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=TokenResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Credenciais inválidas"}
    },
    summary="Fazer login",
    description="Autentica um usuário e retorna um token JWT"
)
async def login(
    request: UserLoginRequest,
    controller: AuthController = Depends(get_auth_controller)
):
    """Endpoint para login de usuário"""
    try:
        return await controller.login(request)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.get(
    "/me",
    response_model=UserResponse,
    responses={
        401: {"model": ErrorResponse, "description": "Token inválido ou expirado"}
    },
    summary="Obter usuário atual",
    description="Retorna os dados do usuário autenticado"
)
async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    controller: AuthController = Depends(get_auth_controller)
):
    """Endpoint para obter dados do usuário autenticado"""
    try:
        token = credentials.credentials
        return await controller.get_current_user(token)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.get(
    "/users",
    response_model=list[UserResponse],
    responses={
        401: {"model": ErrorResponse, "description": "Token inválido ou expirado"}
    },
    summary="Listar usuários",
    description="Retorna lista de usuários ativos para chat"
)
async def list_users(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    controller: AuthController = Depends(get_auth_controller)
):
    """Endpoint para listar usuários disponíveis para chat"""
    try:
        token = credentials.credentials
        # Primeiro verifica se o token é válido
        await controller.get_current_user(token)
        # Depois retorna todos os usuários ativos
        return await controller.list_active_users()
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"}
        )


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Verifica o status do serviço de autenticação"
)
async def health_check():
    """Endpoint de health check"""
    return HealthCheckResponse(status="healthy", service="auth_service")


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Verifica se o serviço está funcionando"
)
async def health_check(
    controller: AuthController = Depends(get_auth_controller)
):
    """Endpoint para health check"""
    return await controller.health_check()
