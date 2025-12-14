"""
Serviço de Token - Camada de Aplicação
Define o contrato para operações com tokens JWT
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional
from datetime import datetime


class ITokenService(ABC):
    """Interface abstrata para o serviço de token"""

    @abstractmethod
    def create_access_token(self, data: Dict, expires_delta: Optional[int] = None) -> str:
        """Cria um token JWT de acesso"""
        pass

    @abstractmethod
    def decode_token(self, token: str) -> Dict:
        """Decodifica e valida um token JWT"""
        pass

    @abstractmethod
    def verify_token(self, token: str) -> bool:
        """Verifica se um token é válido"""
        pass
