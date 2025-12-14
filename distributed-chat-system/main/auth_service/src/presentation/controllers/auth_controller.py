"""
Auth Controller - Camada de Apresentação
Implementa as operações de autenticação definidas no AuthAdapter
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession

from ..adapters.auth_adapter import AuthAdapter
from ..models.auth_models import (
    UserRegisterRequest,
    UserLoginRequest,
    UserResponse,
    TokenResponse,
    HealthCheckResponse
)
from ...application.use_cases.register_user import RegisterUserUseCase
from ...application.use_cases.login_user import LoginUserUseCase
from ...infrastructure.repositories.postgres_user_repository import PostgresUserRepository
from ...infrastructure.services.bcrypt_password_service import BcryptPasswordService
from ...infrastructure.services.jwt_token_service import JWTTokenService


class AuthController(AuthAdapter):
    """Controller de autenticação"""

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.user_repository = PostgresUserRepository(db_session)
        self.password_service = BcryptPasswordService()
        self.token_service = JWTTokenService()

    async def register(self, request: UserRegisterRequest) -> UserResponse:
        """Registra um novo usuário"""
        try:
            use_case = RegisterUserUseCase(
                user_repository=self.user_repository,
                password_service=self.password_service
            )

            user = await use_case.execute(
                username=request.username,
                email=request.email,
                password=request.password,
                full_name=request.full_name,
                avatar_url=request.avatar_url
            )

            return UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                full_name=user.full_name,
                avatar_url=user.avatar_url,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        except ValueError as e:
            raise ValueError(str(e))

    async def login(self, request: UserLoginRequest) -> TokenResponse:
        """Autentica um usuário"""
        try:
            use_case = LoginUserUseCase(
                user_repository=self.user_repository,
                password_service=self.password_service,
                token_service=self.token_service
            )

            result = await use_case.execute(
                username=request.username,
                password=request.password
            )

            user_data = result["user"]
            return TokenResponse(
                access_token=result["access_token"],
                token_type=result["token_type"],
                user=UserResponse(**user_data)
            )
        except ValueError as e:
            raise ValueError(str(e))

    async def get_current_user(self, token: str) -> UserResponse:
        """Obtém o usuário atual baseado no token JWT"""
        try:
            # Decodificar token
            payload = self.token_service.decode_token(token)
            user_id = payload.get("sub")

            if user_id is None:
                raise ValueError("Token inválido")

            # Buscar usuário
            from uuid import UUID
            user = await self.user_repository.get_by_id(UUID(user_id))

            if user is None:
                raise ValueError("Usuário não encontrado")

            return UserResponse(
                id=user.id,
                username=user.username,
                email=user.email,
                full_name=user.full_name,
                avatar_url=user.avatar_url,
                is_active=user.is_active,
                created_at=user.created_at,
                updated_at=user.updated_at
            )
        except Exception as e:
            raise ValueError(f"Erro ao obter usuário: {str(e)}")

    async def list_active_users(self) -> list[UserResponse]:
        """Lista todos os usuários ativos"""
        try:
            users = await self.user_repository.get_all_active()
            return [
                UserResponse(
                    id=user.id,
                    username=user.username,
                    email=user.email,
                    full_name=user.full_name,
                    avatar_url=user.avatar_url,
                    is_active=user.is_active,
                    created_at=user.created_at,
                    updated_at=user.updated_at
                )
                for user in users
            ]
        except Exception as e:
            raise ValueError(f"Erro ao listar usuários: {str(e)}")

    async def health_check(self) -> HealthCheckResponse:
        """Verifica a saúde do serviço"""
        return HealthCheckResponse(
            status="healthy",
            service="auth_service",
            timestamp=datetime.now()
        )
