"""
Serviço de Senha - Camada de Aplicação
Define o contrato para operações com senhas (hash e verificação)
"""
from abc import ABC, abstractmethod


class IPasswordService(ABC):
    """Interface abstrata para o serviço de senha"""

    @abstractmethod
    def hash_password(self, password: str) -> str:
        """Gera hash de uma senha"""
        pass

    @abstractmethod
    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifica se uma senha corresponde ao hash"""
        pass
