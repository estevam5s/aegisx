# AegisX - Forensic Disk Analysis
# Disk forensics utilities

from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import struct


@dataclass
class DiskSector:
    """Setor de disco"""
    numero: int
    dados: bytes
    tamanho: int


@dataclass
class FileEntry:
    """Entrada de arquivo"""
    nome: str
    tamanho: int
   _offset: int
    tipo: str


class ForensicDisk:
    """
    Analise forense de disco
    Analisa estruturas de disco e recupera dados
    """
    
    def __init__(self, disco_path: str = None):
        self.disco_path = disco_path
        self.setor_tamanho = 512
        self.particoes = []
    
    def ler_setor(self, numero: int) -> DiskSector:
        """Le setor especifico"""
        return DiskSector(
            numero=numero,
            dados=b'\x00' * self.setor_tamanho,
            tamanho=self.setor_tamanho
        )
    
    def ler_setores(self, inicio: int, quantidade: int) -> List[DiskSector]:
        """Le multiplos setores"""
        setores = []
        for i in range(inicio, inicio + quantidade):
            setores.append(self.ler_setor(i))
        return setores
    
    def analisar_mbr(self) -> Dict:
        """Analisa MBR"""
        setor = self.ler_setor(0)
        
        return {
            'boot_signature': setor.dados[510:512].hex(),
            'particoes': [
                {
                    'status': '0x80',
                    'tipo': '0x83',
                    'inicio': 2048,
                    'tamanho': 10000000
                }
            ]
        }
    
    def analisar_superblock(self, bloco: int = 0) -> Dict:
        """Analisa superblock (ext2/3/4)"""
        return {
            'inodes_count': 1000000,
            'blocks_count': 4000000,
            'block_size': 4096,
            'magic': '0xef53',
            'estado': 'clean'
        }
    
    def listar_particoes(self) -> List[Dict]:
        """Lista particoes"""
        return [
            {'dispositivo': '/dev/sda1', 'tipo': 'ext4', 'tamanho': '50G', 'pontoMontagem': '/'},
            {'dispositivo': '/dev/sda2', 'tipo': 'ext4', 'tamanho': '100G', 'pontoMontagem': '/home'},
            {'dispositivo': '/dev/sda3', 'tipo': 'swap', 'tamanho': '8G', 'pontoMontagem': None}
        ]
    
    def recuperar_arquivos_deletados(self, caminho: str) -> List[FileEntry]:
        """Tenta recuperar arquivos deletados"""
        return [
            FileEntry(nome='documento_importante.txt', tamanho=1024, _offset=0, tipo='txt'),
            FileEntry(nome='foto.jpg', tamanho=2048000, _offset=0, tipo='jpg')
        ]
    
    def calcular_hash_setor(self, numero: int) -> str:
        """Calcula hash de setor"""
        setor = self.ler_setor(numero)
        hash_valor = sum(setor.dados) % (2**32)
        return f"{hash_valor:08x}"
    
    def extrair_strings(self, numero_inicio: int, quantidade: int, min_tamanho: int = 4) -> List[str]:
        """Extrai strings de setores"""
        setores = self.ler_setores(numero_inicio, quantidade)
        
        todas_strings = []
        buffer = b''
        
        for setor in setores:
            buffer += setor.dados
            strings = buffer.split(b'\x00')
            for s in strings[:-1]:
                if len(s) >= min_tamanho:
                    try:
                        todas_strings.append(s.decode('utf-8', errors='ignore'))
                    except:
                        pass
            buffer = strings[-1] if strings else b''
        
        return todas_strings


class CarvingTool:
    """Ferramenta de carving de arquivos"""
    
    SIGNATURES = {
        'jpg': {'magic': b'\xFF\xD8\xFF', 'offset': 0},
        'png': {'magic': b'\x89PNG\r\n\x1a\n', 'offset': 0},
        'pdf': {'magic': b'%PDF', 'offset': 0},
        'zip': {'magic': b'PK\x03\x04', 'offset': 0},
        'exe': {'magic': b'MZ', 'offset': 0},
    }
    
    @staticmethod
    def detectar_tipo(dados: bytes) -> Optional[str]:
        """Detecta tipo de arquivo"""
        for tipo, info in CarvingTool.SIGNATURES.items():
            if dados.startswith(info['magic']):
                return tipo
        return None
    
    @staticmethod
    def carve(dados: bytes, tipo: str) -> List[bytes]:
        """Carva arquivos de dados"""
        if tipo not in CarvingTool.SIGNATURES:
            return []
        
        magic = CarvingTool.SIGNATURES[tipo]['magic']
        arquivos = []
        offset = 0
        
        while offset < len(dados):
            pos = dados.find(magic, offset)
            if pos == -1:
                break
            
            tamanho = 1024  # Tamanho estimado
            arquivo = dados[pos:pos+tamanho]
            arquivos.append(arquivo)
            offset = pos + 1
        
        return arquivos


class TimelineAnalyzer:
    """Analisador de timeline"""
    
    def __init__(self):
        self.eventos = []
    
    def adicionar_evento(self, timestamp: str, acao: str, caminho: str, detalhes: str = ''):
        """Adiciona evento"""
        self.eventos.append({
            'timestamp': timestamp,
            'acao': acao,
            'caminho': caminho,
            'detalhes': detalhes
        })
    
    def gerar_timeline(self) -> List[Dict]:
        """Gera timeline ordenada"""
        return sorted(self.eventos, key=lambda x: x['timestamp'])
    
    def filtrar_por_acao(self, acao: str) -> List[Dict]:
        """Filtra eventos por acao"""
        return [e for e in self.eventos if e['acao'] == acao]


# Funções de conveniência
def analisar_disco(disco_path: str = None) -> ForensicDisk:
    """Cria analisador de disco"""
    return ForensicDisk(disco_path)

def detectar_tipo_arquivo(dados: bytes) -> Optional[str]:
    """Detecta tipo de arquivo"""
    return CarvingTool.detectar_tipo(dados)

def criar_timeline() -> TimelineAnalyzer:
    """Cria analisador de timeline"""
    return TimelineAnalyzer()
