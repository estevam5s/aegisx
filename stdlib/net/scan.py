# AegisX - Cybersecurity Modules
# Modulo de rede: net.scan

import socket
import struct
import random
from typing import List, Dict, Optional
from dataclasses import dataclass


@dataclass
class Host:
    """Host discovered"""
    ip: str
    porta: int
    estado: str
    servico: Optional[str]


class ScannerRede:
    """
    Scanner de rede - requer permissao security.net.scan
    """
    
    PORTAS_COMUNS = {
        21: 'FTP',
        22: 'SSH',
        23: 'Telnet',
        25: 'SMTP',
        53: 'DNS',
        80: 'HTTP',
        110: 'POP3',
        143: 'IMAP',
        443: 'HTTPS',
        445: 'SMB',
        3306: 'MySQL',
        3389: 'RDP',
        5432: 'PostgreSQL',
        8080: 'HTTP-Alt',
        8443: 'HTTPS-Alt'
    }
    
    def __init__(self, timeout: float = 1.0):
        self.timeout = timeout
        self.hosts_encontrados: List[Host] = []
    
    def scan_porta(self, ip: str, porta: int) -> Host:
        """Escaneia uma porta específica"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        
        try:
            resultado = sock.connect_ex((ip, porta))
            sock.close()
            
            if resultado == 0:
                estado = 'aberta'
                servico = self.PORTAS_COMUNS.get(porta, 'desconhecido')
            else:
                estado = 'fechada'
                servico = None
            
            return Host(ip=ip, porta=porta, estado=estado, servico=servico)
        except socket.error:
            return Host(ip=ip, porta=porta, estado='erro', servico=None)
    
    def scan_range(self, ip_base: str, portas: List[int] = None) -> List[Host]:
        """Escaneia um range de IPs e portas"""
        if portas is None:
            portas = list(self.PORTAS_COMUNS.keys())
        
        self.hosts_encontrados = []
        
        for porta in portas:
            resultado = self.scan_porta(ip_base, porta)
            if resultado.estado == 'aberta':
                self.hosts_encontrados.append(resultado)
        
        return self.hosts_encontrados
    
    def scan_top_ports(self, ip: str, n: int = 10) -> List[Host]:
        """Escaneia as N portas mais comuns"""
        portas = list(self.PORTAS_COMUNS.keys())[:n]
        return self.scan_range(ip, portas)
    
    def ping(self, ip: str) -> bool:
        """Simples ping usando socket connect"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(self.timeout)
        try:
            sock.connect((ip, 80))
            sock.close()
            return True
        except:
            return False


def escanear_rede(alvo: str, portas: List[int] = None) -> List[Dict]:
    """
    Funcao principal para escaneamento de rede
    requer: permissao("security.net.scan")
    """
    scanner = ScannerRede()
    resultados = scanner.scan_range(alvo, portas)
    return [{'ip': h.ip, 'porta': h.porta, 'servico': h.servico} for h in resultados]
