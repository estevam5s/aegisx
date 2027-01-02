# AegisX - Data Structures

from typing import TypeVar, Generic, List, Optional, Any, Iterator
from collections import deque as _deque

T = TypeVar('T')


class Lista(Generic[T]):
    """Lista dinâmica - O(1) append, O(n) insert/remove"""
    
    def __init__(self, elementos: List[T] = None):
        self._dados: List[T] = list(elementos) if elementos else []
    
    def adicionar(self, valor: T) -> None:
        self._dados.append(valor)
    
    def remover(self, indice: int) -> T:
        return self._dados.pop(indice)
    
    def obter(self, indice: int) -> T:
        return self._dados[indice]
    
    def tamanho(self) -> int:
        return len(self._dados)
    
    def vazio(self) -> bool:
        return len(self._dados) == 0
    
    def buscar(self, valor: T) -> int:
        try:
            return self._dados.index(valor)
        except ValueError:
            return -1
    
    def limpar(self) -> None:
        self._dados.clear()
    
    def __iter__(self) -> Iterator[T]:
        return iter(self._dados)
    
    def __len__(self) -> int:
        return len(self._dados)
    
    def __getitem__(self, i: int) -> T:
        return self._dados[i]
    
    def __setitem__(self, i: int, valor: T) -> None:
        self._dados[i] = valor


class Pilha(Generic[T]):
    """Pilha (LIFO) - O(1) push/pop"""
    
    def __init__(self):
        self._dados: List[T] = []
    
    def empilhar(self, valor: T) -> None:
        self._dados.append(valor)
    
    def desempilhar(self) -> T:
        if self.vazio():
            raise IndexError("Pilha vazia")
        return self._dados.pop()
    
    def topo(self) -> Optional[T]:
        return self._dados[-1] if self._dados else None
    
    def vazio(self) -> bool:
        return len(self._dados) == 0
    
    def tamanho(self) -> int:
        return len(self._dados)
    
    def __len__(self) -> int:
        return len(self._dados)


class Fila(Generic[T]):
    """Fila (FIFO) - O(1) enqueue/dequeue"""
    
    def __init__(self):
        self._dados: _deque[T] = _deque()
    
    def enfileirar(self, valor: T) -> None:
        self._dados.append(valor)
    
    def desenfileirar(self) -> T:
        if self.vazio():
            raise IndexError("Fila vazia")
        return self._dados.popleft()
    
    def frente(self) -> Optional[T]:
        return self._dados[0] if self._dados else None
    
    def vazio(self) -> bool:
        return len(self._dados) == 0
    
    def tamanho(self) -> int:
        return len(self._dados)
    
    def __len__(self) -> int:
        return len(self._dados)


class NoArvore(Generic[T]):
    """Nó de árvore binária"""
    
    def __init__(self, valor: T, esquerda: 'NoArvore[T]' = None, 
                 direita: 'NoArvore[T]' = None):
        self.valor = valor
        self.esquerda = esquerda
        self.direita = direita


class ArvoreBinaria(Generic[T]):
    """Árvore Binária de Busca - O(log n) busca, O(n) pior caso"""
    
    def __init__(self):
        self.raiz: Optional[NoArvore[T]] = None
        self._tamanho = 0
    
    def inserir(self, valor: T) -> None:
        if self.raiz is None:
            self.raiz = NoArvore(valor)
            self._tamanho += 1
            return
        
        atual = self.raiz
        while True:
            if valor < atual.valor:
                if atual.esquerda is None:
                    atual.esquerda = NoArvore(valor)
                    self._tamanho += 1
                    return
                atual = atual.esquerda
            else:
                if atual.direita is None:
                    atual.direita = NoArvore(valor)
                    self._tamanho += 1
                    return
                atual = atual.direita
    
    def buscar(self, valor: T) -> bool:
        atual = self.raiz
        while atual:
            if valor == atual.valor:
                return True
            elif valor < atual.valor:
                atual = atual.esquerda
            else:
                atual = atual.direita
        return False
    
    def tamanho(self) -> int:
        return self._tamanho
    
    def vazio(self) -> bool:
        return self._tamanho == 0


class NoListaLigada(Generic[T]):
    """Nó de lista ligada"""
    
    def __init__(self, valor: T, proximo: 'NoListaLigada[T]' = None):
        self.valor = valor
        self.proximo = proximo


class ListaLigada(Generic[T]):
    """Lista Ligada - O(1) insert at head, O(n) busca"""
    
    def __init__(self):
        self._cabeca: Optional[NoListaLigada[T]] = None
        self._tamanho = 0
    
    def inserir_inicio(self, valor: T) -> None:
        novo = NoListaLigada(valor, self._cabeca)
        self._cabeca = novo
        self._tamanho += 1
    
    def inserir_fim(self, valor: T) -> None:
        novo = NoListaLigada(valor)
        if self._cabeca is None:
            self._cabeca = novo
        else:
            atual = self._cabeca
            while atual.proximo:
                atual = atual.proximo
            atual.proximo = novo
        self._tamanho += 1
    
    def buscar(self, valor: T) -> bool:
        atual = self._cabeca
        while atual:
            if atual.valor == valor:
                return True
            atual = atual.proximo
        return False
    
    def tamanho(self) -> int:
        return self._tamanho
    
    def vazio(self) -> bool:
        return self._tamanho == 0


class TabelaHash(Generic[T]):
    """Tabela Hash - O(1) média para insert/search/delete"""
    
    def __init__(self, capacidade: int = 16):
        self._capacidade = capacidade
        self._tabela: List[List[tuple]] = [[] for _ in range(capacidade)]
        self._tamanho = 0
    
    def _hash(self, chave: Any) -> int:
        return hash(chave) % self._capacidade
    
    def inserir(self, chave: Any, valor: T) -> None:
        idx = self._hash(chave)
        for i, (k, v) in enumerate(self._tabela[idx]):
            if k == chave:
                self._tabela[idx][i] = (chave, valor)
                return
        self._tabela[idx].append((chave, valor))
        self._tamanho += 1
    
    def buscar(self, chave: Any) -> Optional[T]:
        idx = self._hash(chave)
        for k, v in self._tabela[idx]:
            if k == chave:
                return v
        return None
    
    def remover(self, chave: Any) -> bool:
        idx = self._hash(chave)
        for i, (k, v) in enumerate(self._tabela[idx]):
            if k == chave:
                del self._tabela[idx][i]
                self._tamanho -= 1
                return True
        return False
    
    def tamanho(self) -> int:
        return self._tamanho
    
    def __getitem__(self, chave: Any) -> T:
        resultado = self.buscar(chave)
        if resultado is None:
            raise KeyError(chave)
        return resultado
    
    def __setitem__(self, chave: Any, valor: T) -> None:
        self.inserir(chave, valor)


class HeapMin(Generic[T]):
    """Heap de Mínimo - O(log n) insert/extract"""
    
    def __init__(self):
        self._dados: List[T] = []
    
    def inserir(self, valor: T) -> None:
        self._dados.append(valor)
        self._subir(len(self._dados) - 1)
    
    def extrair_min(self) -> T:
        if self.vazio():
            raise IndexError("Heap vazio")
        
        min_val = self._dados[0]
        ultimo = self._dados.pop()
        
        if not self.vazio():
            self._dados[0] = ultimo
            self._descer(0)
        
        return min_val
    
    def _subir(self, i: int) -> None:
        while i > 0:
            pai = (i - 1) // 2
            if self._dados[i] < self._dados[pai]:
                self._dados[i], self._dados[pai] = self._dados[pai], self._dados[i]
                i = pai
            else:
                break
    
    def _descer(self, i: int) -> None:
        n = len(self._dados)
        while True:
            menor = i
            esquerda = 2 * i + 1
            direita = 2 * i + 2
            
            if esquerda < n and self._dados[esquerda] < self._dados[menor]:
                menor = esquerda
            if direita < n and self._dados[direita] < self._dados[menor]:
                menor = direita
            
            if menor != i:
                self._dados[i], self._dados[menor] = self._dados[menor], self._dados[i]
                i = menor
            else:
                break
    
    def vazio(self) -> bool:
        return len(self._dados) == 0
    
    def tamanho(self) -> int:
        return len(self._dados)


# Big O Complexity Reference:
# ======================================
# Estrutura    | Buscar | Inserir | Remover | Espaco
# -------------|--------|---------|---------|--------
# Lista        | O(n)   | O(1)*   | O(n)    | O(n)
# Pilha        | O(n)   | O(1)    | O(1)    | O(n)
# Fila         | O(n)   | O(1)    | O(1)    | O(n)
# Arvore Bin.  | O(log n)| O(log n)| O(log n)| O(n)
# Lista Ligada | O(n)   | O(1)**  | O(1)**  | O(n)
# Tabela Hash  | O(1)***| O(1)*** | O(1)*** | O(n)
# Heap         | O(n)   | O(log n)| O(log n)| O(n)
#
# * O(1) append no final
# ** Inserir/remover no inicio
# *** Média, O(n) pior caso
