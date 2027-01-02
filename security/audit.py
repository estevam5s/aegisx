"""
AegisX Security - Audit Logger
Sistema de auditoria
"""

import os
import json
import logging
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
import threading


class AuditLevel(Enum):
    """Níveis de auditoria"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class AuditEventType(Enum):
    """Tipos de eventos auditáveis"""
    # Execução
    EXECUTION_START = "execution.start"
    EXECUTION_END = "execution.end"
    EXECUTION_ERROR = "execution.error"
    
    # Permissões
    PERMISSION_GRANT = "permission.grant"
    PERMISSION_DENIED = "permission.denied"
    PERMISSION_REVOKE = "permission.revoke"
    TRUST_LEVEL_CHANGE = "trust.level.change"
    
    # Segurança
    SANDBOX_VIOLATION = "sandbox.violation"
    SUSPICIOUS_ACTIVITY = "suspicious.activity"
    BRUTE_FORCE_ATTEMPT = "brute.force.attempt"
    
    # Rede
    NETWORK_SCAN = "network.scan"
    PACKET_SNIFF = "packet.sniff"
    CONNECTION_ATTEMPT = "connection.attempt"
    
    # Arquivos
    FILE_READ = "file.read"
    FILE_WRITE = "file.write"
    FILE_DELETE = "file.delete"
    
    # Criptografia
    ENCRYPT_OPERATION = "encrypt.operation"
    DECRYPT_OPERATION = "decrypt.operation"
    HASH_OPERATION = "hash.operation"
    
    # Módulos
    MODULE_LOAD = "module.load"
    MODULE_EXECUTE = "module.execute"
    MODULE_UNLOAD = "module.unload"


@dataclass
class AuditEvent:
    """Evento de auditoria"""
    id: str
    tipo: str
    nivel: str
    mensagem: str
    timestamp: str
    usuario: str = "system"
    ip_origem: Optional[str] = None
    detalhes: Dict[str, Any] = field(default_factory=dict)
    stack_trace: Optional[str] = None
    
    def to_dict(self) -> Dict:
        return asdict(self)
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)


class AuditLogger:
    """
    Sistema de Auditoria AegisX
    Registra todas as operações sensíveis
    """
    
    def __init__(self, log_file: str = None, console_output: bool = True,
                 level: AuditLevel = AuditLevel.INFO):
        self.log_file = log_file
        self.console_output = console_output
        self.level = level
        self.events: List[AuditEvent] = []
        self.event_counter = 0
        self.lock = threading.Lock()
        
        # Configurar logging Python
        self._setup_logging()
        
        # Criar diretório de logs se necessário
        if self.log_file:
            log_dir = os.path.dirname(self.log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir)
    
    def _setup_logging(self):
        """Configura sistema de logging"""
        self.logger = logging.getLogger('AegisX')
        self.logger.setLevel(getattr(logging, self.level.value))
        
        # Console handler
        if self.console_output:
            ch = logging.StreamHandler()
            ch.setLevel(getattr(logging, self.level.value))
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            ch.setFormatter(formatter)
            self.logger.addHandler(ch)
    
    def _generate_event_id(self) -> str:
        """Gera ID único para evento"""
        self.event_counter += 1
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        return f"AEGX-{timestamp}-{self.event_counter:06d}"
    
    def log(self, level: str, tipo: str, mensagem: str, 
            detalhes: Dict[str, Any] = None, usuario: str = "system",
            ip_origem: str = None, stack_trace: str = None):
        """Registra um evento de auditoria"""
        
        with self.lock:
            event = AuditEvent(
                id=self._generate_event_id(),
                tipo=tipo,
                nivel=level.upper(),
                mensagem=mensagem,
                timestamp=datetime.now().isoformat(),
                usuario=usuario,
                ip_origem=ip_origem,
                detalhes=detalhes or {},
                stack_trace=stack_trace
            )
            
            self.events.append(event)
            
            # Log no sistema Python
            log_level = getattr(logging, level.upper(), logging.INFO)
            self.logger.log(log_level, f"[{tipo}] {mensagem}")
            
            # Escrever no arquivo
            if self.log_file:
                self._write_to_file(event)
            
            return event
    
    def _write_to_file(self, event: AuditEvent):
        """Escreve evento no arquivo"""
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(event.to_json() + '\n')
        except Exception as e:
            self.logger.error(f"Erro ao escrever log: {e}")
    
    # Métodos de conveniência
    def log_execution_start(self, programa: str, args: List[str] = None):
        """Registra início de execução"""
        return self.log(
            "INFO",
            AuditEventType.EXECUTION_START.value,
            f"Iniciando execucao: {programa}",
            detalhes={'programa': programa, 'argumentos': args}
        )
    
    def log_execution_end(self, programa: str, duracao: float, resultado: Any = None):
        """Registra fim de execução"""
        return self.log(
            "INFO",
            AuditEventType.EXECUTION_END.value,
            f"Execucao finalizada: {programa}",
            detalhes={
                'programa': programa,
                'duracao_segundos': duracao,
                'resultado': str(resultado)[:100]
            }
        )
    
    def log_execution_error(self, programa: str, erro: Exception):
        """Registra erro de execução"""
        return self.log(
            "ERROR",
            AuditEventType.EXECUTION_ERROR.value,
            f"Erro na execucao: {programa}",
            detalhes={
                'programa': programa,
                'erro_tipo': type(erro).__name__,
                'erro_mensagem': str(erro)
            },
            stack_trace=None
        )
    
    def log_permission_grant(self, permissao: str, usuario: str = "system"):
        """Registra concessão de permissão"""
        return self.log(
            "INFO",
            AuditEventType.PERMISSION_GRANT.value,
            f"Permissao concedida: {permissao}",
            detalhes={'permissao': permissao, 'concedida_por': usuario}
        )
    
    def log_permission_denied(self, permissao: str, motivo: str = None):
        """Registra negação de permissão"""
        return self.log(
            "WARNING",
            AuditEventType.PERMISSION_DENIED.value,
            f"Permissao negada: {permissao}",
            detalhes={'permissao': permissao, 'motivo': motivo}
        )
    
    def log_trust_level_change(self, nivel_anterior: str, nivel_novo: str):
        """Registra mudança de nível de confiança"""
        return self.log(
            "WARNING",
            AuditEventType.TRUST_LEVEL_CHANGE.value,
            f"Trust level alterado: {nivel_anterior} -> {nivel_novo}",
            detalhes={'nivel_anterior': nivel_anterior, 'nivel_novo': nivel_novo}
        )
    
    def log_sandbox_violation(self, violacao: str, detalhes: Dict = None):
        """Registra violação de sandbox"""
        return self.log(
            "WARNING",
            AuditEventType.SANDBOX_VIOLATION.value,
            f"Sandbox violado: {violacao}",
            detalhes=detalhes or {}
        )
    
    def log_network_scan(self, alvo: str, portas: List[int] = None):
        """Registra scan de rede"""
        return self.log(
            "INFO",
            AuditEventType.NETWORK_SCAN.value,
            f"Network scan: {alvo}",
            detalhes={'alvo': alvo, 'portas': portas}
        )
    
    def log_packet_sniff(self, interface: str, filtro: str = None):
        """Registra sniffing de pacotes"""
        return self.log(
            "INFO",
            AuditEventType.PACKET_SNIFF.value,
            f"Packet sniff: {interface}",
            detalhes={'interface': interface, 'filtro': filtro}
        )
    
    def log_file_access(self, operacao: str, caminho: str):
        """Registra acesso a arquivo"""
        tipo_evento = {
            'read': AuditEventType.FILE_READ.value,
            'write': AuditEventType.FILE_WRITE.value,
            'delete': AuditEventType.FILE_DELETE.value,
        }.get(operacao, AuditEventType.FILE_READ.value)
        
        return self.log(
            "INFO",
            tipo_evento,
            f"Arquivo {operacao}: {caminho}",
            detalhes={'operacao': operacao, 'caminho': caminho}
        )
    
    def log_crypto_operation(self, operacao: str, algoritmo: str, detalhes: Dict = None):
        """Registra operação criptográfica"""
        tipo_evento = {
            'encrypt': AuditEventType.ENCRYPT_OPERATION.value,
            'decrypt': AuditEventType.DECRYPT_OPERATION.value,
            'hash': AuditEventType.HASH_OPERATION.value,
        }.get(operacao.lower(), AuditEventType.ENCRYPT_OPERATION.value)
        
        return self.log(
            "INFO",
            tipo_evento,
            f"Crypto {operacao}: {algoritmo}",
            detalhes={'operacao': operacao, 'algoritmo': algoritmo, **(detalhes or {})}
        )
    
    def get_events(self, tipo: str = None, nivel: str = None,
                   inicio: datetime = None, fim: datetime = None) -> List[AuditEvent]:
        """Consulta eventos"""
        resultados = self.events
        
        if tipo:
            resultados = [e for e in resultados if e.tipo == tipo]
        
        if nivel:
            resultados = [e for e in resultados if e.nivel == nivel.upper()]
        
        if inicio:
            resultados = [e for e in resultados 
                         if datetime.fromisoformat(e.timestamp) >= inicio]
        
        if fim:
            resultados = [e for e in resultados 
                         if datetime.fromisoformat(e.timestamp) <= fim]
        
        return resultados
    
    def get_events_summary(self) -> Dict:
        """Retorna resumo de eventos"""
        total = len(self.events)
        por_nivel = {}
        por_tipo = {}
        
        for event in self.events:
            por_nivel[event.nivel] = por_nivel.get(event.nivel, 0) + 1
            por_tipo[event.tipo] = por_tipo.get(event.tipo, 0) + 1
        
        return {
            'total': total,
            'por_nivel': por_nivel,
            'por_tipo': por_tipo
        }
    
    def export_json(self, arquivo: str):
        """Exporta eventos para JSON"""
        with open(arquivo, 'w', encoding='utf-8') as f:
            json.dump([e.to_dict() for e in self.events], f, ensure_ascii=False, indent=2)
    
    def clear(self):
        """Limpa eventos em memória"""
        with self.lock:
            self.events.clear()
            self.event_counter = 0


# Instância global de auditoria
_global_audit_logger: Optional[AuditLogger] = None


def get_audit_logger() -> AuditLogger:
    """Obtém instância global de auditoria"""
    global _global_audit_logger
    if _global_audit_logger is None:
        _global_audit_logger = AuditLogger()
    return _global_audit_logger


def set_audit_logger(logger: AuditLogger):
    """Define instância global de auditoria"""
    global _global_audit_logger
    _global_audit_logger = logger


if __name__ == '__main__':
    # Teste
    logger = AuditLogger(console_output=True, level=AuditLevel.DEBUG)
    
    logger.log_execution_start("teste.agx", ["arg1", "arg2"])
    logger.log_permission_grant("security.net.scan")
    logger.log_network_scan("192.168.1.0/24", [22, 80, 443])
    logger.log_execution_end("teste.agx", 1.5, "OK")
    
    print("\nResumo:")
    print(logger.get_events_summary())
