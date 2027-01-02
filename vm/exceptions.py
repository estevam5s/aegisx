"""
AegisX Exception System - Sistema de Exceções Completo
Hierarquia de exceções para a linguagem AegisX
"""

from typing import Any, Optional, List, Dict, Callable
from dataclasses import dataclass, field
from enum import Enum


class AegisExceptionType(Enum):
    """Tipos de exceções AegisX"""
    BASE = "excecao"
    RUNTIME = "excecaoRuntime"
    VALUE = "excecaoValor"
    TYPE = "excecaoTipo"
    INDEX = "excecaoIndice"
    KEY = "excecaoChave"
    NAME = "excecaoNome"
    SYNTAX = "excecaoSintaxe"
    IMPORT = "excecaoImport"
    SECURITY = "excecaoSeguranca"
    PERMISSION = "excecaoPermissao"
    SANDBOX = "excecaoSandbox"
    NETWORK = "excecaoRede"
    IO = "excecaoIO"
    DIVISION = "excecaoDivisao"
    OVERFLOW = "excecaoOverflow"
    ASSERTION = "excecaoAfirmacao"
    TIMEOUT = "excecaoTempoEsgotado"
    CANCEL = "excecaoCancelamento"
    STOP_ITERATION = "excecaoPararIteracao"


@dataclass
class ExceptionInfo:
    """Informações sobre uma exceção"""
    tipo: AegisExceptionType
    mensagem: str
    arquivo: Optional[str] = None
    linha: int = 0
    coluna: int = 0
    causa: Optional['AegisException'] = None
    stack_trace: List[str] = field(default_factory=list)


class AegisException(Exception):
    """
    Classe base para todas as exceções AegisX
    """
    
    def __init__(self, mensagem: str, causa: Optional['AegisException'] = None,
                 arquivo: Optional[str] = None, linha: int = 0, coluna: int = 0):
        self.tipo = AegisExceptionType.BASE
        self.mensagem = mensagem
        self.causa = causa
        self.arquivo = arquivo
        self.linha = linha
        self.coluna = coluna
        self.stack_trace: List[str] = []
        
        super().__init__(self._format_message())
    
    def _format_message(self) -> str:
        """Formata mensagem de erro completa"""
        location = f" (linha {self.linha}"
        if self.arquivo:
            location = f" ({self.arquivo}:{self.linha}"
        location += ")" if location.endswith(")") else ")"
        
        msg = f"[{self.tipo.value}]{location}: {self.mensagem}"
        
        if self.causa:
            msg += f"\nCausa: {self.causa.mensagem}"
        
        return msg
    
    def set_stack_trace(self, trace: List[str]):
        """Define stack trace"""
        self.stack_trace = trace
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte exceção para dicionário"""
        return {
            "tipo": self.tipo.value,
            "mensagem": self.mensagem,
            "arquivo": self.arquivo,
            "linha": self.linha,
            "coluna": self.coluna,
            "causa": self.causa.to_dict() if self.causa else None,
            "stack_trace": self.stack_trace
        }


class RuntimeError(AegisException):
    """Erro em tempo de execução geral"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.RUNTIME


class ValueError(AegisException):
    """Valor inválido"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.VALUE


class TypeError(AegisException):
    """Tipo incompatível"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.TYPE


class IndexError(AegisException):
    """Índice fora do intervalo"""
    def __init__(self, mensagem: str = "Índice fora do intervalo", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.INDEX


class KeyError(AegisException):
    """Chave não encontrada"""
    def __init__(self, mensagem: str = "Chave não encontrada", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.KEY


class NameError(AegisException):
    """Nome não encontrado"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.NAME


class SyntaxError(AegisException):
    """Erro de sintaxe"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.SYNTAX


class ImportError(AegisException):
    """Erro ao importar módulo"""
    def __init__(self, mensagem: str, modulo: str = "", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.IMPORT
        self.modulo = modulo


class SecurityException(AegisException):
    """Exceção de segurança geral"""
    def __init__(self, mensagem: str, **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.SECURITY


class PermissionException(SecurityException):
    """Exceção de permissão negada"""
    def __init__(self, mensagem: str = "Permissão negada", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.PERMISSION


class SandboxException(SecurityException):
    """Exceção de sandbox"""
    def __init__(self, mensagem: str = "Ação bloqueada pelo sandbox", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.SANDBOX


class IOError(AegisException):
    """Erro de entrada/saída"""
    def __init__(self, mensagem: str, arquivo: str = "", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.IO
        self.arquivo = arquivo


class DivisionByZeroError(AegisException):
    """Divisão por zero"""
    def __init__(self, mensagem: str = "Divisão por zero", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.DIVISION


class AssertionError(AegisException):
    """Afirmação falhou"""
    def __init__(self, mensagem: str = "Afirmação falhou", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.ASSERTION


class StopIterationError(AegisException):
    """Iterador esgotado"""
    def __init__(self, mensagem: str = "Iterador esgotado", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.STOP_ITERATION


class TimeoutError(AegisException):
    """Tempo esgotado"""
    def __init__(self, mensagem: str = "Tempo esgotado", **kwargs):
        super().__init__(mensagem, **kwargs)
        self.tipo = AegisExceptionType.TIMEOUT


EXCEPTION_MAP = {
    "excecao": AegisException,
    "excecaoRuntime": RuntimeError,
    "excecaoValor": ValueError,
    "excecaoTipo": TypeError,
    "excecaoIndice": IndexError,
    "excecaoChave": KeyError,
    "excecaoNome": NameError,
    "excecaoSintaxe": SyntaxError,
    "excecaoImport": ImportError,
    "excecaoSeguranca": SecurityException,
    "excecaoPermissao": PermissionException,
    "excecaoSandbox": SandboxException,
    "excecaoIO": IOError,
    "excecaoDivisao": DivisionByZeroError,
    "excecaoAfirmacao": AssertionError,
    "excecaoPararIteracao": StopIterationError,
    "excecaoTempoEsgotado": TimeoutError,
}


def criar_excecao(tipo: str, mensagem: str, **kwargs) -> AegisException:
    """Factory function para criar exceções"""
    exc_class = EXCEPTION_MAP.get(tipo, AegisException)
    return exc_class(mensagem, **kwargs)


def obter_tipo_excecao(exc: Exception) -> AegisExceptionType:
    """Obtém o tipo de exceção AegisX de uma exceção Python"""
    for tipo, cls in EXCEPTION_MAP.items():
        if isinstance(exc, cls):
            return AegisExceptionType(tipo)
    return AegisExceptionType.BASE


# Exception Handler para a VM
class ExceptionHandler:
    """
    Gerenciador de exceções para a VM
    """
    
    def __init__(self):
        self.exception_stack: List[AegisException] = []
        self.handlers: Dict[AegisExceptionType, Callable] = {}
        self.finally_stack: List[Callable] = []
    
    def raise_exception(self, exc: AegisException):
        """Lança uma exceção"""
        self.exception_stack.append(exc)
    
    def handle_exception(self, exc: AegisException) -> bool:
        """Tenta tratar uma exceção"""
        handler = self.handlers.get(exc.tipo)
        if handler:
            try:
                handler(exc)
                return True
            except:
                return False
        return False
    
    def has_exception(self) -> bool:
        """Verifica se há exceção ativa"""
        return len(self.exception_stack) > 0
    
    def get_exception(self) -> Optional[AegisException]:
        """Obtém exceção ativa"""
        if self.exception_stack:
            return self.exception_stack[-1]
        return None
    
    def clear_exception(self):
        """Limpa exceção atual"""
        if self.exception_stack:
            self.exception_stack.pop()
    
    def clear_all(self):
        """Limpa todas as exceções"""
        self.exception_stack.clear()
    
    def register_handler(self, tipo: AegisExceptionType, handler: Callable):
        """Registra handler para tipo de exceção"""
        self.handlers[tipo] = handler
    
    def push_finally(self, func: Callable):
        """Adiciona função finally"""
        self.finally_stack.append(func)
    
    def pop_finally(self) -> Optional[Callable]:
        """Remove e retorna função finally"""
        if self.finally_stack:
            return self.finally_stack.pop()
        return None
    
    def execute_finally(self):
        """Executa todos os finally pendentes"""
        while self.finally_stack:
            func = self.finally_stack.pop()
            try:
                func()
            except Exception as e:
                self.raise_exception(AegisException(f"Erro em finally: {str(e)}"))


# Inicializar handler global
exception_handler = ExceptionHandler()


if __name__ == '__main__':
    print("=== Teste do Sistema de Exceções ===")
    
    try:
        raise ValueError("Valor inválido!", linha=10, coluna=5)
    except AegisException as e:
        print(f"Exceção capturada: {e.tipo.value}")
        print(f"Mensagem: {e.mensagem}")
        print(f"Linha: {e.linha}, Coluna: {e.coluna}")
    
    exc = criar_excecao("excecaoIndice", "Índice 10 fora do intervalo", 
                        arquivo="teste.agx", linha=25)
    print(f"\nExceção criada: {exc.tipo.value}: {exc.mensagem}")
    
    handler = ExceptionHandler()
    handler.raise_exception(ValueError("Teste"))
    print(f"\nExceção ativa: {handler.has_exception()}")
    print(f"Exceção: {handler.get_exception()}")
