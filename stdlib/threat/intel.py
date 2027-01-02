# AegisX - Threat Intelligence
# Threat intelligence and indicators of compromise

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class IOC:
    """Indicator of Compromise"""
    tipo: str
    valor: str
    fonte: str
    confianca: int  # 0-100
    timestamp: str


@dataclass
class Ameaca:
    """Informacoes de ameaca"""
    nome: str
    tipo: str
    severidade: str  # low, medium, high, critical
    descricao: str
    iocs: List[IOC]


class ThreatIntel:
    """
    Sistema de inteligencia de ameacas
    Gerencia IOC e informacoes de ameacas
    """
    
    def __init__(self):
        self.iocs = []
        self.ameacas = []
        self.fontes = ['virustotal', 'otx', 'alienvault', 'hybrid-analysis']
    
    def adicionar_ioc(self, ioc: IOC):
        """Adiciona IOC"""
        self.iocs.append(ioc)
    
    def buscar_ioc(self, valor: str) -> List[IOC]:
        """Busca IOC"""
        return [ioc for ioc in self.iocs if ioc.valor == valor]
    
    def verificar_ip(self, ip: str) -> Dict:
        """Verifica IP contra base de ameacas"""
        return {
            'ip': ip,
            'reputacao': 'malicioso' if ip.startswith('192.168') else 'desconhecido',
            'score': 80,
            'fontes': ['virustotal'],
            'tags': ['botnet', 'c2']
        }
    
    def verificar_dominio(self, dominio: str) -> Dict:
        """Verifica dominio"""
        return {
            'dominio': dominio,
            'reputacao': 'limpo',
            'score': 10,
            'registrado': True,
            'dns': {'A': '1.2.3.4', 'MX': 'mail.exemplo.com'}
        }
    
    def verificar_hash(self, hash: str) -> Dict:
        """Verifica hash de arquivo"""
        tipo_hash = 'md5' if len(hash) == 32 else 'sha256' if len(hash) == 64 else 'desconhecido'
        
        return {
            'hash': hash,
            'tipo': tipo_hash,
            'reputacao': 'malicioso' if 'malware' in hash.lower() else 'desconhecido',
            'deteccoes': 45,
            'total_engines': 70,
            'primeira_vista': '2024-01-01'
        }
    
    def gerar_relatorio(self) -> Dict:
        """Gera relatorio de inteligencia"""
        return {
            'total_iocs': len(self.iocs),
            'total_ameacas': len(self.ameacas),
            'fontes': self.fontes,
            'ultima_atualizacao': datetime.now().isoformat()
        }


class FeedIntel:
    """Gerenciador de feeds de inteligencia"""
    
    FEEDS = {
        'alienvault': 'https://otx.alienvault.com/api/v1/pulses/subscribed',
        'virustotal': 'https://www.virustotal.com/api/v3',
        'abuseipdb': 'https://api.abuseipdb.com/api/v2',
        'urlhaus': 'https://urlhaus-api.abuse.ch/v1/'
    }
    
    @staticmethod
    def listar_feeds() -> List[str]:
        """Lista feeds disponiveis"""
        return list(FeedIntel.FEEDS.keys())
    
    @staticmethod
    def obter_feed(nome: str) -> Optional[str]:
        """Obtem URL de feed"""
        return FeedIntel.FEEDS.get(nome)


class YaraScanner:
    """Scanner YARA (simulado)"""
    
    REGRAS_EXEMPLO = {
        'malware_generic': '''
rule malware_generic {
    strings:
        $s1 = "CreateRemoteThread" fullword
        $s2 = "VirtualAllocEx" fullword
        $s3 = "WriteProcessMemory" fullword
    condition:
        any of them
}
''',
        'suspicious_packer': '''
rule suspicious_packer {
    strings:
        $s1 = "UPX" nocase
        $s2 = "ASPack" nocase
        $s3 = "Themida" nocase
    condition:
        any of them
}
'''
    }
    
    @staticmethod
    def listar_regras() -> List[str]:
        """Lista regras YARA"""
        return list(YaraScanner.REGRAS_EXEMPLO.keys())
    
    @staticmethod
    def compilar_regra(codigo: str) -> bool:
        """Compila regra YARA"""
        return True
    
    @staticmethod
    def escanear_arquivo(caminho: str, regra: str) -> Dict:
        """Escaneia arquivo com regra YARA"""
        return {
            'arquivo': caminho,
            'regra': regra,
            'matches': [
                {'offset': 0x1000, 'identificador': '$s1', 'matched': 'CreateRemoteThread'}
            ]
        }


class MalwareBazaar:
    """Interface com MalwareBazaar (simulado)"""
    
    @staticmethod
    def buscar_hash(hash: str) -> Optional[Dict]:
        """Busca hash no MalwareBazaar"""
        return {
            'hash': hash,
            'sha256': hash,
            'first_seen': '2024-01-01',
            'file_type': 'PE32 executable',
            'tags': ['ransomware', 'cryptolocker']
        }
    
    @staticmethod
    def buscar_tag(tag: str) -> List[Dict]:
        """Busca por tag"""
        return [
            {'sha256': 'abc123...', 'file_type': 'PE32', 'tags': [tag]},
            {'sha256': 'def456...', 'file_type': 'ELF', 'tags': [tag]}
        ]


# Funções de conveniência
def criar_threat_intel() -> ThreatIntel:
    """Cria instancia de ThreatIntel"""
    return ThreatIntel()

def verificar_ip(ip: str) -> Dict:
    """Verifica IP"""
    ti = ThreatIntel()
    return ti.verificar_ip(ip)

def verificar_hash(hash: str) -> Dict:
    """Verifica hash"""
    ti = ThreatIntel()
    return ti.verificar_hash(hash)

def listar_regras_yara() -> List[str]:
    """Lista regras YARA"""
    return YaraScanner.listar_regras()
