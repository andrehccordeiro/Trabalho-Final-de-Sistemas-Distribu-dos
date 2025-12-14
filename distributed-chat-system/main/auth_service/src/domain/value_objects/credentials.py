"""
Value Objects - Camada de Domínio
Objetos de valor imutáveis que representam conceitos do domínio
"""
import re
from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True)
class Email:
    """Value Object que representa um email válido"""
    
    value: str
    EMAIL_REGEX: ClassVar[str] = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    def __post_init__(self):
        if not self._is_valid():
            raise ValueError(f"Email inválido: {self.value}")

    def _is_valid(self) -> bool:
        """Valida o formato do email"""
        return bool(re.match(self.EMAIL_REGEX, self.value))

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Username:
    """Value Object que representa um username válido"""
    
    value: str
    MIN_LENGTH: ClassVar[int] = 3
    MAX_LENGTH: ClassVar[int] = 50
    USERNAME_REGEX: ClassVar[str] = r'^[a-zA-Z0-9_-]+$'

    def __post_init__(self):
        if not self._is_valid():
            raise ValueError(
                f"Username inválido: deve ter entre {self.MIN_LENGTH} e "
                f"{self.MAX_LENGTH} caracteres e conter apenas letras, "
                f"números, _ e -"
            )

    def _is_valid(self) -> bool:
        """Valida o formato do username"""
        if not (self.MIN_LENGTH <= len(self.value) <= self.MAX_LENGTH):
            return False
        return bool(re.match(self.USERNAME_REGEX, self.value))

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class Password:
    """Value Object que representa uma senha"""
    
    value: str
    MIN_LENGTH: ClassVar[int] = 6

    def __post_init__(self):
        if not self._is_valid():
            raise ValueError(
                f"Senha inválida: deve ter no mínimo {self.MIN_LENGTH} caracteres"
            )

    def _is_valid(self) -> bool:
        """Valida a senha"""
        return len(self.value) >= self.MIN_LENGTH

    def __str__(self) -> str:
        return self.value
