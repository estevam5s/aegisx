"""
AegisX Security - Permission Manager
Sistema de gerenciamento de permissões
"""

from typing import Set, Dict, List, Optional
from enum import Enum
from dataclasses import dataclass, field
from datetime import datetime


class TrustLevel(Enum):
    """Níveis de confiança"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    ROOT_LAB = "root-lab"


class Permission(Enum):
    """Permissões disponíveis"""
    # Rede
    NET_SCAN = "security.net.scan"
    NET_CONNECT = "security.net.connect"
    PACKET_SNIFF = "security.packet.sniff"
    
    # Sistema de arquivos
    FS_READ = "security.fs.read"
    FS_WRITE = "security.fs.write"
    FS_DELETE = "security.fs.delete"
    
    # Criptografia
    CRYPTO_ENCRYPT = "security.crypto.encrypt"
    CRYPTO_DECRYPT = "security.crypto.decrypt"
    CRYPTO_HASH = "security.crypto.hash"
    
    # Memória
    MEMORY_READ = "security.memory.read"
    MEMORY_WRITE = "security.memory.write"
    
    # Exploit (apenas root-lab)
    EXPLOIT_LAB = "security.exploit.lab"
    
    # Forense
    FORENSIC_DISK = "security.forensic.disk"
    FORENSIC_MEMORY = "security.forensic.memory"
    
    # Inteligência de ameaças
    THREAT_INTEL = "security.threat.intel"
    
    # Módulos internos
    MODULE_IMPORT = "security.module.import"
    MODULE_EXECUTE = "security.module.execute"


# Permissões por nível de confiança
TRUST_LEVEL_PERMISSIONS = {
    TrustLevel.LOW: {
        Permission.FS_READ,
        Permission.CRYPTO_HASH,
    },
    TrustLevel.MEDIUM: {
        Permission.FS_READ,
        Permission.FS_WRITE,
        Permission.CRYPTO_ENCRYPT,
        Permission.CRYPTO_DECRYPT,
        Permission.CRYPTO_HASH,
    },
    TrustLevel.HIGH: {
        Permission.FS_READ,
        Permission.FS_WRITE,
        Permission.FS_DELETE,
        Permission.CRYPTO_ENCRYPT,
        Permission.CRYPTO_DECRYPT,
        Permission.CRYPTO_HASH,
        Permission.NET_CONNECT,
        Permission.THREAT_INTEL,
    },
    TrustLevel.ROOT_LAB: set(Permission),  # Todas as permissões
}


@dataclass
class PermissionGrant:
    """Concessão de permissão"""
    permissao: Permission
    concedida_por: str = "system"
    timestamp: datetime = field(default_factory=datetime.now)
    expiracao: Optional[datetime] = None
    revogada: bool = False


class PermissionError(Exception):
    """Erro de permissão"""
    def __init__(self, mensagem, permissao=None):
        self.mensagem = mensagem
        self.permissao = permissao
        super().__init__(mensagem)


class PermissionManager:
    """
    Gerenciador de Permissões AegisX
    Controla acesso a operações sensíveis
    """
    
    def __init__(self):
        self.trust_level = TrustLevel.LOW
        self.permissoes_explicitas: Set[Permission] = set()
        self.permissoes_revogadas: Set[Permission] = set()
        self.grant_history: List[PermissionGrant] = []
        self.denied_log: List[dict] = []
        
    def set_trust_level(self, level: str):
        """Define nível de confiança"""
        try:
            self.trust_level = TrustLevel(level)
        except ValueError:
            raise PermissionError(f"Nível de confiança inválido: {level}")
    
    def get_trust_level(self) -> TrustLevel:
        """Obtém nível de confiança atual"""
        return self.trust_level
    
    def grant(self, permission: str, granted_by: str = "user"):
        """Concede permissão explícita"""
        try:
            perm = Permission(permission)
            self.permissoes_explicitas.add(perm)
            
            grant = PermissionGrant(
                permissao=perm,
                concedida_por=granted_by
            )
            self.grant_history.append(grant)
            
        except ValueError:
            raise PermissionError(f"Permissão inválida: {permission}")
    
    def revoke(self, permission: str):
        """Revoga permissão"""
        try:
            perm = Permission(permission)
            self.permissoes_explicitas.discard(perm)
            self.permissoes_revogadas.add(perm)
        except ValueError:
            raise PermissionError(f"Permissão inválida: {permission}")
    
    def has_permission(self, permission: str) -> bool:
        """Verifica se tem permissão"""
        try:
            perm = Permission(permission)
            
            # Verificar se foi revogada
            if perm in self.permissoes_revogadas:
                return False
            
            # Verificar se foi concedida explicitamente
            if perm in self.permissoes_explicitas:
                return True
            
            # Verificar nível de confiança
            permissoes_nivel = TRUST_LEVEL_PERMISSIONS.get(self.trust_level, set())
            return perm in permissoes_nivel
            
        except ValueError:
            return False
    
    def check_permission(self, permission: str):
        """Verifica permissão e levanta exceção se não tiver"""
        if not self.has_permission(permission):
            self.denied_log.append({
                'permissao': permission,
                'trust_level': self.trust_level.value,
                'timestamp': datetime.now().isoformat()
            })
            raise PermissionError(
                f"Permissão negada: {permission}",
                permission
            )
    
    def require_permission(self, permission: str):
        """Decorator para requerer permissão"""
        def decorator(func):
                def wrapper(*args, **kwargs):
                    self.check_permission(permission)
                    return func(*args, **kwargs)
                return wrapper
        return decorator
    
    def get_available_permissions(self) -> Set[Permission]:
        """Retorna permissões disponíveis no nível atual"""
        base = TRUST_LEVEL_PERMISSIONS.get(self.trust_level, set())
        return base | self.permissoes_explicitas
    
    def get_denied_log(self) -> List[dict]:
        """Retorna log de negações"""
        return self.denied_log
    
    def get_grant_history(self) -> List[PermissionGrant]:
        """Retorna histórico de concessões"""
        return self.grant_history


def require_permission(permission: str):
    """Decorator para requerer permissão"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            # Isso seria implementado com acesso ao PermissionManager global
            return func(*args, **kwargs)
        return wrapper
    return decorator


if __name__ == '__main__':
    pm = PermissionManager()
    pm.set_trust_level('medium')
    
    print(f"Trust Level: {pm.get_trust_level().value}")
    print(f"Hash permission: {pm.has_permission('security.crypto.hash')}")
    print(f"Exploit permission: {pm.has_permission('security.exploit.lab')}")
    
    pm.grant('security.exploit.lab')
    print(f"Exploit after grant: {pm.has_permission('security.exploit.lab')}")
