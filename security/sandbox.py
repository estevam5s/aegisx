"""
AegisX Security - Sandbox System
Sistema de isolamento de código
"""

import sys
import os
import io
import tempfile
import shutil
from typing import Any, Dict, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import json


class SandboxLevel(Enum):
    """Níveis de sandbox"""
    NONE = 0       # Sem isolamento
    BASIC = 1      # Isolamento básico
    STRICT = 2     # Isolamento estrito
    MAXIMUM = 3    # Isolamento máximo


@dataclass
class SandboxConfig:
    """Configuração do sandbox"""
    nivel: SandboxLevel = SandboxLevel.BASIC
    permitir_rede: bool = False
    permitir_arquivos: bool = False
    permitir_subprocessos: bool = False
    permitir_memoria: bool = False
    permitir_reflexao: bool = False
    tempo_maximo_executando: float = 30.0
    memoria_maxima_mb: int = 256
    permitir_modulos_externos: bool = False
    diretorio_trabalho: Optional[str] = None


@dataclass
class Recurso:
    """Recurso de sistema"""
    nome: str
    tipo: str
    acesso: str  # 'read', 'write', 'execute'
    permitido: bool = True


class SandboxViolation(Exception):
    """Violação de sandbox"""
    def __init__(self, mensagem, recurso=None):
        self.mensagem = mensagem
        self.recurso = recurso
        super().__init__(mensagem)


class Sandbox:
    """
    Sistema de Sandbox para AegisX
    Isola código não confiável
    """
    
    def __init__(self, permission_manager=None, config: SandboxConfig = None):
        self.permission_manager = permission_manager
        self.config = config or SandboxConfig()
        self.recursos_bloqueados: List[str] = []
        self.violacoes: List[dict] = []
        self.execution_count = 0
        self.start_time = None
        
        # Criar diretório de trabalho temporário
        if self.config.diretorio_trabalho:
            self.work_dir = self.config.diretorio_trabalho
        else:
            self.work_dir = tempfile.mkdtemp(prefix='aegisx_sandbox_')
    
    def enter(self):
        """Iniciar execução em sandbox"""
        self.execution_count += 1
        self.start_time = datetime.now()
        
        if self.config.nivel == SandboxLevel.NONE:
            return
        
        # Aplicar restrições
        self._apply_restrictions()
    
    def exit(self):
        """Finalizar execução em sandbox"""
        if self.config.nivel == SandboxLevel.NONE:
            return
        
        # Limpar recursos
        self._cleanup()
    
    def check_operation(self, operacao: str, recurso: Any = None) -> bool:
        """Verifica se operação é permitida"""
        
        # Registrar tentativa
        violacao = {
            'operacao': operacao,
            'recurso': str(recurso) if recurso else None,
            'timestamp': datetime.now().isoformat(),
            'nivel': self.config.nivel.value
        }
        
        # Verificar berdasarkan nível de sandbox
        if self.config.nivel == SandboxLevel.NONE:
            return True
        
        if self.config.nivel == SandboxLevel.BASIC:
            return self._check_basic(operacao, recurso, violacao)
        
        if self.config.nivel == SandboxLevel.STRICT:
            return self._check_strict(operacao, recurso, violacao)
        
        if self.config.nivel == SandboxLevel.MAXIMUM:
            return self._check_maximum(operacao, recurso, violacao)
        
        return False
    
    def _check_basic(self, operacao: str, recurso: Any, violacao: dict) -> bool:
        """Verificação básica"""
        
        operacoes_permitidas = {
            'print', 'input', 'len', 'str', 'int', 'float', 'bool',
            'list', 'dict', 'tuple', 'range', 'enumerate', 'zip',
            'abs', 'max', 'min', 'sum', 'round', 'sorted', 'reversed'
        }
        
        if operacao in operacoes_permitidas:
            return True
        
        # Rede
        if operacao in ('socket', 'connect', 'send', 'recv'):
            if self.config.permitir_rede:
                return True
            violacao['motivo'] = 'rede nao permitida'
            self._register_violation(violacao)
            return False
        
        # Arquivos
        if operacao in ('open', 'read', 'write', 'delete'):
            if self.config.permitir_arquivos:
                return True
            violacao['motivo'] = 'arquivos nao permitidos'
            self._register_violation(violacao)
            return False
        
        violacao['motivo'] = 'operacao nao permitida'
        self._register_violation(violacao)
        return False
    
    def _check_strict(self, operacao: str, recurso: Any, violacao: dict) -> bool:
        """Verificação estrita - whitelist"""
        
        # Lista branca de operações
        whitelist = {
            'print', 'str', 'int', 'float', 'bool', 'len',
            'list', 'dict', 'tuple', 'range', 'enumerate',
            'zip', 'abs', 'max', 'min', 'sum', 'sorted',
            'reversed', 'range', 'map', 'filter'
        }
        
        if operacao in whitelist:
            # Verificar argumentos
            return self._verify_arguments(operacao, recurso, violacao)
        
        violacao['motivo'] = 'operacao nao na whitelist'
        self._register_violation(violacao)
        return False
    
    def _check_maximum(self, operacao: str, recurso: Any, violacao: dict) -> bool:
        """Verificação máxima - apenas operações seguras"""
        
        # Apenas operações puramente matemáticas e de string
        safe_operations = {
            'abs', 'max', 'min', 'sum', 'round', 'pow',
            'str', 'int', 'float', 'bool', 'len',
            'ord', 'chr', 'hex', 'oct', 'bin'
        }
        
        if operacao in safe_operations:
            return True
        
        violacao['motivo'] = 'operacao nao segura para maximum sandbox'
        self._register_violation(violacao)
        return False
    
    def _verify_arguments(self, operacao: str, recurso: Any, violacao: dict) -> bool:
        """Verifica argumentos da operação"""
        
        # Não permitir caminhos absolutos
        if isinstance(recurso, str):
            if recurso.startswith('/') or ':' in recurso[:2]:
                violacao['motivo'] = 'caminho absoluto nao permitido'
                self._register_violation(violacao)
                return False
        
        return True
    
    def _apply_restrictions(self):
        """Aplica restrições do sistema"""
        
        if self.config.nivel >= SandboxLevel.STRICT:
            # Não permitir imports perigosos
            dangerous_modules = [
                'os', 'sys', 'subprocess', 'socket',
                'requests', 'urllib', 'http',
                'ctypes', 'gc', 'sys'
            ]
            
            # Adicionar ao bloqueio
            self.recursos_bloqueados.extend(dangerous_modules)
    
    def _cleanup(self):
        """Limpa recursos do sandbox"""
        
        # Remover diretório de trabalho
        if os.path.exists(self.work_dir):
            try:
                shutil.rmtree(self.work_dir)
            except:
                pass
    
    def _register_violation(self, violacao: dict):
        """Registra violação"""
        self.violacoes.append(violacao)
        
        if self.permission_manager:
            # Notificar permission manager
            pass
    
    def get_violations(self) -> List[dict]:
        """Retorna lista de violações"""
        return self.violacoes
    
    def get_violation_count(self) -> int:
        """Retorna número de violações"""
        return len(self.violacoes)
    
    def reset(self):
        """Reseta o sandbox"""
        self.violacoes = []
        self.execution_count = 0
    
    def __enter__(self):
        """Contexto Enter"""
        self.enter()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Contexto Exit"""
        self.exit()
        return False


class SandboxPolicy:
    """
    Políticas de Sandbox
    Define políticas de segurança
    """
    
    @staticmethod
    def policy_web_app() -> SandboxConfig:
        """Política para aplicação web"""
        return SandboxConfig(
            nivel=SandboxLevel.STRICT,
            permitir_rede=True,
            permitir_arquivos=False,
            tempo_maximo_executando=30.0,
            memoria_maxima_mb=128
        )
    
    @staticmethod
    def policy_cli() -> SandboxConfig:
        """Política para CLI"""
        return SandboxConfig(
            nivel=SandboxLevel.BASIC,
            permitir_rede=False,
            permitir_arquivos=True,
            permitir_subprocessos=False,
            tempo_maximo_executando=60.0,
            memoria_maxima_mb=256
        )
    
    @staticmethod
    def policy_untrusted() -> SandboxConfig:
        """Política para código não confiável"""
        return SandboxConfig(
            nivel=SandboxLevel.MAXIMUM,
            permitir_rede=False,
            permitir_arquivos=False,
            permitir_subprocessos=False,
            tempo_maximo_executando=10.0,
            memoria_maxima_mb=64
        )
    
    @staticmethod
    def policy_exploit_lab() -> SandboxConfig:
        """Política para laboratório de exploits"""
        return SandboxConfig(
            nivel=SandboxLevel.NONE,
            permitir_rede=True,
            permitir_arquivos=True,
            permitir_subprocessos=True,
            permitir_memoria=True,
            permitir_reflexao=True,
            permitir_modulos_externos=True,
            tempo_maximo_executando=300.0,
            memoria_maxima_mb=1024
        )


def create_sandbox(level: str = 'basic', permission_manager=None) -> Sandbox:
    """Factory para criar sandbox"""
    config_map = {
        'none': SandboxConfig(nivel=SandboxLevel.NONE),
        'basic': SandboxConfig(nivel=SandboxLevel.BASIC),
        'strict': SandboxConfig(nivel=SandboxLevel.STRICT),
        'maximum': SandboxConfig(nivel=SandboxLevel.MAXIMUM),
    }
    
    config = config_map.get(level.lower(), SandboxConfig())
    return Sandbox(permission_manager, config)


if __name__ == '__main__':
    # Teste
    sandbox = create_sandbox('basic')
    
    with sandbox:
        print("Executando em sandbox...")
        sandbox.check_operation('print', 'teste')
    
    print(f"Violações: {sandbox.get_violation_count()}")
