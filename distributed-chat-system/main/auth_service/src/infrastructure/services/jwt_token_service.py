"""
Implementação do Serviço de Token - Camada de Infraestrutura
Implementa a interface ITokenService usando JWT (python-jose)
"""
import os
from datetime import datetime, timedelta
from typing import Dict, Optional
from jose import JWTError, jwt

from ...application.services.token_service import ITokenService

# Configurações JWT
SECRET_KEY = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_EXPIRATION", "3600"))


class JWTTokenService(ITokenService):
    """Implementação do serviço de token usando JWT"""

    def __init__(
        self,
        secret_key: str = SECRET_KEY,
        algorithm: str = ALGORITHM,
        expire_minutes: int = ACCESS_TOKEN_EXPIRE_MINUTES
    ):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.expire_minutes = expire_minutes

    def create_access_token(
        self,
        data: Dict,
        expires_delta: Optional[int] = None
    ) -> str:
        """
        Cria um token JWT de acesso
        
        Args:
            data: Dados a serem incluídos no token (payload)
            expires_delta: Tempo de expiração em segundos (opcional)
            
        Returns:
            Token JWT codificado
        """
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + timedelta(seconds=expires_delta)
        else:
            expire = datetime.utcnow() + timedelta(seconds=self.expire_minutes)
        
        to_encode.update({"exp": expire})
        
        encoded_jwt = jwt.encode(
            to_encode,
            self.secret_key,
            algorithm=self.algorithm
        )
        
        return encoded_jwt

    def decode_token(self, token: str) -> Dict:
        """
        Decodifica e valida um token JWT
        
        Args:
            token: Token JWT a ser decodificado
            
        Returns:
            Payload do token decodificado
            
        Raises:
            ValueError: Se o token for inválido ou expirado
        """
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return payload
        except JWTError as e:
            raise ValueError(f"Token inválido: {str(e)}")

    def verify_token(self, token: str) -> bool:
        """
        Verifica se um token é válido
        
        Args:
            token: Token JWT a ser verificado
            
        Returns:
            True se o token for válido, False caso contrário
        """
        try:
            self.decode_token(token)
            return True
        except ValueError:
            return False
