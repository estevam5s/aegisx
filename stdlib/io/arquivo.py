"""
AegisX Standard Library - IO Module
Módulos de Entrada/Saída
"""

import os
import sys
import io
from typing import Any, Optional, List, Dict, BinaryIO, TextIO


class Arquivo:
    """Wrapper para operações de arquivo"""
    
    def __init__(self, handle: Any, modo: str, caminho: str = ""):
        self._handle = handle
        self._modo = modo
        self._caminho = caminho
        self._fechado = False
    
    def ler(self, tamanho: int = -1) -> str:
        """Lê do arquivo"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        return self._handle.read(tamanho)
    
    def ler_linha(self) -> str:
        """Lê uma linha"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        return self._handle.readline()
    
    def ler_linhas(self) -> List[str]:
        """Lê todas as linhas"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        return self._handle.readlines()
    
    def escrever(self, texto: str):
        """Escreve no arquivo"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        self._handle.write(texto)
    
    def escrever_linhas(self, linhas: List[str]):
        """Escreve múltiplas linhas"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        self._handle.writelines(linhas)
    
    def buscar(self, posicao: int, origem: int = 0):
        """Busca posição no arquivo"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        self._handle.seek(posicao, origem)
    
    def tell(self) -> int:
        """Retorna posição atual"""
        if self._fechado:
            raise IOError("Arquivo fechado")
        return self._handle.tell()
    
    def fechar(self):
        """Fecha o arquivo"""
        if not self._fechado:
            self._handle.close()
            self._fechado = True
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.fechar()
    
    @property
    def fechado(self) -> bool:
        return self._fechado
    
    @property
    def modo(self) -> str:
        return self._modo
    
    @property
    def caminho(self) -> str:
        return self._caminho


def abrir(caminho: str, modo: str = 'r') -> Arquivo:
    """Abre um arquivo"""
    try:
        handle = open(caminho, modo)
        return Arquivo(handle, modo, caminho)
    except FileNotFoundError:
        raise IOError(f"Arquivo não encontrado: {caminho}")
    except PermissionError:
        raise IOError(f"Permissão negada: {caminho}")


def ler(caminho: str, encoding: str = 'utf-8') -> str:
    """Lê conteúdo de arquivo"""
    with abrir(caminho, 'r') as f:
        return f.ler()


def escrever(caminho: str, conteudo: str, encoding: str = 'utf-8'):
    """Escreve conteúdo em arquivo"""
    with abrir(caminho, 'w') as f:
        f.escrever(conteudo)


def existe(caminho: str) -> bool:
    """Verifica se arquivo existe"""
    return os.path.exists(caminho)


def eh_arquivo(caminho: str) -> bool:
    """Verifica se é arquivo"""
    return os.path.isfile(caminho)


def eh_diretorio(caminho: str) -> bool:
    """Verifica se é diretório"""
    return os.path.isdir(caminho)


def tamanho(caminho: str) -> int:
    """Retorna tamanho do arquivo"""
    return os.path.getsize(caminho)


def listar_diretorio(caminho: str) -> List[str]:
    """Lista arquivos em diretório"""
    if not eh_diretorio(caminho):
        raise IOError(f"Não é diretório: {caminho}")
    return os.listdir(caminho)


def criar_diretorio(caminho: str):
    """Cria diretório"""
    os.makedirs(caminho, exist_ok=True)


def remover_arquivo(caminho: str):
    """Remove arquivo"""
    os.remove(caminho)


def remover_diretorio(caminho: str):
    """Remove diretório"""
    os.rmdir(caminho)


def copiar_arquivo(origem: str, destino: str):
    """Copia arquivo"""
    import shutil
    shutil.copy2(origem, destino)


def mover_arquivo(origem: str, destino: str):
    """Move arquivo"""
    import shutil
    shutil.move(origem, destino)


class Console:
    """Wrapper para console"""
    
    @staticmethod
    def ler(prompt: str = "") -> str:
        """Lê entrada do usuário"""
        return input(prompt)
    
    @staticmethod
    def escrever(texto: str):
        """Escreve no console"""
        print(texto, end='')
    
    @staticmethod
    def limpar():
        """Limpa o console"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def cor(texto: str, codigo: int) -> str:
        """Aplica cor ao texto"""
        return f"\033[{codigo}m{texto}\033[0m"


class Path:
    """Manipulação de paths"""
    
    def __init__(self, caminho: str):
        self._caminho = caminho
    
    def join(self, *parts: str) -> 'Path':
        return Path(os.path.join(self._caminho, *parts))
    
    def parent(self) -> 'Path':
        return Path(os.path.dirname(self._caminho))
    
    def name(self) -> str:
        return os.path.basename(self._caminho)
    
    def stem(self) -> str:
        return os.path.splitext(os.path.basename(self._caminho))[0]
    
    def ext(self) -> str:
        return os.path.splitext(self._caminho)[1]
    
    def exists(self) -> bool:
        return os.path.exists(self._caminho)
    
    def is_file(self) -> bool:
        return os.path.isfile(self._caminho)
    
    def is_dir(self) -> bool:
        return os.path.isdir(self._caminho)
    
    def __str__(self) -> str:
        return self._caminho
    
    def __fspath__(self):
        return self._caminho


if __name__ == '__main__':
    print("=== Teste de IO ===")
    
    with abrir('teste.txt', 'w') as f:
        f.escrever("Olá, AegisX!\n")
        f.escrever("Linguagem de programação")
    
    with abrir('teste.txt', 'r') as f:
        print("Conteúdo:", f.ler())
    
    print("Existe:", existe('teste.txt'))
    print("Tamanho:", tamanho('teste.txt'))
    
    remover_arquivo('teste.txt')
    print("Arquivo removido")
