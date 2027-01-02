# AegisX - Cybersecurity Modules
# Modulo de captura de pacotes: packet.sniff

import socket
import struct
import time
from typing import List, Dict, Optional, Callable
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Pacote:
    """Pacote capturado"""
    timestamp: datetime
    source_ip: str
    dest_ip: str
    source_port: int
    dest_port: int
    protocolo: str
    tamanho: int
    dados: bytes


class SnifferPacotes:
    """
    Sniffer de pacotes - requer permissao security.packet.sniff
    ATENCAO: Requer privilegios de root em sistemas Unix
    """
    
    def __init__(self, interface: str = None, filtro: str = None):
        self.interface = interface
        self.filtro = filtro
        self.socket_raw = None
        self.pacotes: List[Pacote] = []
        self.executando = False
    
    def iniciar(self) -> bool:
        """Inicia o sniffer"""
        try:
            self.socket_raw = socket.socket(socket.AF_INET, socket.SOCK_RAW, socket.IPPROTO_TCP)
            self.socket_raw.setsockopt(socket.SOL_IP, socket.IP_HDRINCL, 1)
            self.executando = True
            return True
        except PermissionError:
            print("ERRO: Permissao negada. Execute como root/admin.")
            return False
        except Exception as e:
            print(f"ERRO ao iniciar sniffer: {e}")
            return False
    
    def capturar(self, quantidade: int = 10, timeout: float = 5.0) -> List[Pacote]:
        """Captura N pacotes"""
        if not self.socket_raw:
            return []
        
        self.socket_raw.settimeout(timeout)
        pacotes = []
        
        for _ in range(quantidade):
            try:
                dados, addr = self.socket_raw.recvfrom(65535)
                pacote = self._parse_packet(dados)
                if pacote:
                    pacotes.append(pacote)
            except socket.timeout:
                break
        
        self.pacotes.extend(pacotes)
        return pacotes
    
    def _parse_packet(self, dados: bytes) -> Optional[Pacote]:
        """Parseia um pacote IP"""
        if len(dados) < 20:
            return None
        
        # Parse IP header
        versao_ihl = dados[0]
        versao = versao_ihl >> 4
        ihl = (versao_ihl & 0xF) * 4
        
        tipo_protocolo = dados[9]
        ip_origem = socket.inet_ntoa(dados[12:16])
        ip_destino = socket.inet_ntoa(dados[16:20])
        
        # TCP/UDP ports se disponivel
        porta_origem = 0
        porta_destino = 0
        protocolo = 'OUTRO'
        
        if tipo_protocolo == 6 and len(dados) >= ihl + 4:  # TCP
            porta_origem = struct.unpack('!H', dados[ihl:ihl+2])[0]
            porta_destino = struct.unpack('!H', dados[ihl+2:ihl+4])[0]
            protocolo = 'TCP'
        elif tipo_protocolo == 17 and len(dados) >= ihl + 4:  # UDP
            porta_origem = struct.unpack('!H', dados[ihl:ihl+2])[0]
            porta_destino = struct.unpack('!H', dados[ihl+2:ihl+4])[0]
            protocolo = 'UDP'
        elif tipo_protocolo == 1:  # ICMP
            protocolo = 'ICMP'
        
        return Pacote(
            timestamp=datetime.now(),
            source_ip=ip_origem,
            dest_ip=ip_destino,
            source_port=porta_origem,
            dest_port=porta_destino,
            protocolo=protocolo,
            tamanho=len(dados),
            dados=dados
        )
    
    def parar(self):
        """Para o sniffer"""
        self.executando = False
        if self.socket_raw:
            self.socket_raw.close()
    
    def obter_estatisticas(self) -> Dict:
        """Retorna estatisticas da captura"""
        if not self.pacotes:
            return {'total': 0}
        
        protocolos = {}
        for p in self.pacotes:
            protocolos[p.protocolo] = protocolos.get(p.protocolo, 0) + 1
        
        return {
            'total': len(self.pacotes),
            'por_protocolo': protocolos,
            'tamanho_total': sum(p.tamanho for p in self.pacotes)
        }


def sniff(interface: str = None, quantidade: int = 10, 
          filtro: str = None) -> List[Dict]:
    """
    Funcao principal para captura de pacotes
    requer: permissao("security.packet.sniff")
    """
    sniffer = SnifferPacotes(interface=interface, filtro=filtro)
    
    if not sniffer.iniciar():
        return []
    
    pacotes = sniffer.capturar(quantidade)
    sniffer.parar()
    
    return [
        {
            'timestamp': p.timestamp.isoformat(),
            'source_ip': p.source_ip,
            'dest_ip': p.dest_ip,
            'source_port': p.source_port,
            'dest_port': p.dest_port,
            'protocolo': p.protocolo,
            'tamanho': p.tamanho
        }
        for p in pacotes
    ]
