"""
Implementação do Serviço de Senha - Camada de Infraestrutura
Implementa a interface IPasswordService usando bcrypt
"""
import bcrypt

from ...application.services.password_service import IPasswordService


class BcryptPasswordService(IPasswordService):
    """Implementação do serviço de senha usando bcrypt"""

    def hash_password(self, password: str) -> str:
        """
        Gera hash de uma senha usando bcrypt
        
        Args:
            password: Senha em texto plano
            
        Returns:
            Hash da senha
        """
        # Converter senha para bytes
        password_bytes = password.encode('utf-8')
        # Gerar salt e hash
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        # Retornar hash como string
        return hashed.decode('utf-8')

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """
        Verifica se uma senha corresponde ao hash
        
        Args:
            plain_password: Senha em texto plano
            hashed_password: Hash da senha
            
        Returns:
            True se a senha corresponder, False caso contrário
        """
        try:
            # Converter para bytes
            password_bytes = plain_password.encode('utf-8')
            hashed_bytes = hashed_password.encode('utf-8')
            # Verificar
            return bcrypt.checkpw(password_bytes, hashed_bytes)
        except Exception:
            return False
