"""
Modelos Pydantic - Camada de Apresentação
Define os schemas para requisições e respostas da API REST
"""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRegisterRequest(BaseModel):
    """Schema para requisição de registro de usuário"""
    username: str = Field(..., min_length=3, max_length=50, description="Nome de usuário único")
    email: EmailStr = Field(..., description="Email do usuário")
    password: str = Field(..., min_length=6, description="Senha do usuário")
    full_name: Optional[str] = Field(None, max_length=100, description="Nome completo")
    avatar_url: Optional[str] = Field(None, max_length=255, description="URL do avatar")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "username": "johndoe",
            "email": "john@example.com",
            "password": "securepass123",
            "full_name": "John Doe",
            "avatar_url": "https://example.com/avatar.jpg"
        }
    })


class UserLoginRequest(BaseModel):
    """Schema para requisição de login"""
    username: str = Field(..., description="Username ou email")
    password: str = Field(..., description="Senha do usuário")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "username": "johndoe",
            "password": "securepass123"
        }
    })


class UserResponse(BaseModel):
    """Schema para resposta com dados do usuário"""
    id: UUID
    username: str
    email: str
    full_name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, json_schema_extra={
        "example": {
            "id": "123e4567-e89b-12d3-a456-426614174000",
            "username": "johndoe",
            "email": "john@example.com",
            "full_name": "John Doe",
            "avatar_url": "https://example.com/avatar.jpg",
            "is_active": True,
            "created_at": "2024-01-01T10:00:00",
            "updated_at": "2024-01-01T10:00:00"
        }
    })


class TokenResponse(BaseModel):
    """Schema para resposta de token JWT"""
    access_token: str = Field(..., description="Token JWT de acesso")
    token_type: str = Field(default="bearer", description="Tipo do token")
    user: UserResponse = Field(..., description="Dados do usuário autenticado")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
            "token_type": "bearer",
            "user": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "username": "johndoe",
                "email": "john@example.com",
                "full_name": "John Doe",
                "is_active": True
            }
        }
    })


class ErrorResponse(BaseModel):
    """Schema para resposta de erro"""
    detail: str = Field(..., description="Mensagem de erro")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "detail": "Username já está em uso"
        }
    })


class HealthCheckResponse(BaseModel):
    """Schema para resposta de health check"""
    status: str = Field(..., description="Status do serviço")
    service: str = Field(..., description="Nome do serviço")
    timestamp: datetime = Field(..., description="Timestamp da verificação")

    model_config = ConfigDict(json_schema_extra={
        "example": {
            "status": "healthy",
            "service": "auth_service",
            "timestamp": "2024-01-01T10:00:00"
        }
    })
