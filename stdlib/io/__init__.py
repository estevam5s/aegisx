# AegisX IO Module
from .arquivo import (
    Arquivo, abrir, ler, escrever, existe,
    eh_arquivo, eh_diretorio, tamanho, listar_diretorio,
    criar_diretorio, remover_arquivo, remover_diretorio,
    copiar_arquivo, mover_arquivo, Console, Path
)

__all__ = [
    'Arquivo', 'abrir', 'ler', 'escrever', 'existe',
    'eh_arquivo', 'eh_diretorio', 'tamanho', 'listar_diretorio',
    'criar_diretorio', 'remover_arquivo', 'remover_diretorio',
    'copiar_arquivo', 'mover_arquivo', 'Console', 'Path'
]
