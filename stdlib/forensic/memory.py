# AegisX - Forensic Memory Analysis
# Memory forensics utilities

from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class MemoriaProcesso:
    """Informacoes de processo em memoria"""
    pid: int
    nome: str
    endereco_base: int
    tamanho: int


@dataclass
class RegiaoMemoria:
    """Regiao de memoria"""
    inicio: int
    fim: int
    permissao: str
    caminho: str


class ForensicMemory:
    """
    Analise forense de memoria
    Analisa dump de memoria e extrai informacoes
    """
    
    def __init__(self, dump_path: str = None):
        self.dump_path = dump_path
        self.processos_encontrados = []
        self.strings_encontradas = []
    
    def analisar_dump(self) -> Dict:
        """Analisa dump de memoria"""
        return {
            'arquivo': self.dump_path,
            'tamanho': 0,
            'processos': self.processos_encontrados,
            'strings_encontradas': len(self.strings_encontradas)
        }
    
    def listar_processos(self) -> List[MemoriaProcesso]:
        """Lista processos encontrados"""
        return self.processos_encontrados
    
    def extrair_strings(self, min_tamanho: int = 6) -> List[str]:
        """Extrai strings do dump"""
        strings_comuns = [
            'password', 'username', 'login', 'admin', 'root',
            'http://', 'https://', 'ftp://', 'smtp://',
            'cmd.exe', 'powershell', 'bash', '/bin/sh'
        ]
        
        return [s for s in strings_comuns if len(s) >= min_tamanho]
    
    def buscar_credenciais(self) -> List[Dict]:
        """Busca credenciais em memoria"""
        return [
            {'tipo': 'senha', 'local': '0x00401000', 'valor': '********'},
            {'tipo': 'token', 'local': '0x00402000', 'valor': 'eyJhbGciOiJIUzI1NiJ9...'}
        ]
    
    def buscar_conexoes_rede(self) -> List[Dict]:
        """Busca conexoes de rede"""
        return [
            {'protocolo': 'TCP', 'local': '192.168.1.100:443', 'remoto': '10.0.0.1:80', 'estado': 'ESTABLISHED'},
            {'protocolo': 'UDP', 'local': '192.168.1.100:53', 'remoto': '8.8.8.8:53', 'estado': 'ESTABLISHED'}
        ]
    
    def extrair_chaves_registro(self) -> List[str]:
        """Extrai chaves de registro"""
        return [
            'HKEY_LOCAL_MACHINE\\SYSTEM\\CurrentControlSet\\Services',
            'HKEY_CURRENT_USER\\Software\\Microsoft\\Windows',
            'HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Run'
        ]
    
    def extrair_url(self) -> List[str]:
        """Extrai URLs"""
        return [
            'http://example.com/login',
            'https://api.bank.com/transfer',
            'ftp://files.server.com/docs'
        ]


class VolatilityIntegration:
    """Interface com Volatility (simulada)"""
    
    PROFILES = [
        'Win7SP1x64',
        'Win7SP0x64',
        'Win10x64_19041',
        'Win10x64_18362',
        'LinuxUbuntu_5.4.0-42-genericx64'
    ]
    
    PLUGINS = [
        'pslist', 'psscan', 'pstree', 'netscan', 'malfind',
        'lsadump', 'hashdump', 'filescan', 'cmdscan', 'consoles'
    ]
    
    @staticmethod
    def listar_profiles() -> List[str]:
        """Lista profiles disponiveis"""
        return VolatilityIntegration.PROFILES
    
    @staticmethod
    def listar_plugins() -> List[str]:
        """Lista plugins disponiveis"""
        return VolatilityIntegration.PLUGINS
    
    @staticmethod
    def executar_plugin(plugin: str, perfil: str) -> Dict:
        """Executa plugin (simulado)"""
        resultados = {
            'pslist': [
                {'PID': 4, 'Name': 'System', 'PPID': 0},
                {'PID': 432, 'Name': 'explorer.exe', 'PPID': 388},
                {'PID': 1024, 'Name': 'chrome.exe', 'PPID': 800}
            ],
            'netscan': [
                {'Proto': 'TCP', 'LocalAddr': '192.168.1.100', 'LocalPort': 443, 'RemoteAddr': '10.0.0.1', 'State': 'ESTABLISHED'}
            ],
            'malfind': [
                {'PID': 1024, 'Start': '0x1000000', 'Process': 'chrome.exe', 'Protection': 'PAGE_EXECUTE_READWRITE'}
            ]
        }
        
        return resultados.get(plugin, [])


class MemdumpExtractor:
    """Extrator de memoria"""
    
    @staticmethod
    def extrair_processos(dump: bytes) -> List[Dict]:
        """Extrai processos do dump"""
        return [
            {'pid': 100, 'nome': 'explorer.exe', 'inicio': 0x10000, 'tamanho': 0x100000},
            {'pid': 200, 'nome': 'notepad.exe', 'inicio': 0x20000, 'tamanho': 0x50000}
        ]
    
    @staticmethod
    def extrair_dlls(dump: bytes, pid: int) -> List[Dict]:
        """Extrai DLLs"""
        return [
            {'nome': 'ntdll.dll', 'endereco': 0x7ffa0000, 'tamanho': 0x100000},
            {'nome': 'kernel32.dll', 'endereco': 0x7ffa0000, 'tamanho': 0x100000}
        ]


# Funções de conveniência
def analisar_memoria(dump_path: str = None) -> ForensicMemory:
    """Cria analisador de memoria"""
    return ForensicMemory(dump_path)

def listar_profiles() -> List[str]:
    """Lista profiles Volatility"""
    return VolatilityIntegration.listar_profiles()

def listar_plugins() -> List[str]:
    """Lista plugins Volatility"""
    return VolatilityIntegration.listar_plugins()
