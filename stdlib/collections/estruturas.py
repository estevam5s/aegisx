"""
AegisX Standard Library - Collections Module
Estruturas de dados avançadas
"""

from typing import Any, List, Dict, Optional, Iterator, Callable, Tuple
from collections import deque as _deque
import heapq


class Pilha:
    """Estrutura de dados Stack (LIFO)"""
    
    def __init__(self):
        self._items: List[Any] = []
    
    def push(self, item: Any):
        """Adiciona item ao topo"""
        self._items.append(item)
    
    def pop(self) -> Any:
        """Remove e retorna item do topo"""
        if self.vazia():
            raise IndexError("Pilha vazia")
        return self._items.pop()
    
    def peek(self) -> Any:
        """Retorna item do topo sem remover"""
        if self.vazia():
            raise IndexError("Pilha vazia")
        return self._items[-1]
    
    def vazia(self) -> bool:
        """Verifica se pilha está vazia"""
        return len(self._items) == 0
    
    def tamanho(self) -> int:
        """Retorna tamanho"""
        return len(self._items)
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __iter__(self) -> Iterator:
        return iter(reversed(self._items))
    
    def __repr__(self) -> str:
        return f"Pilha({self._items})"


class Fila:
    """Estrutura de dados Queue (FIFO)"""
    
    def __init__(self):
        self._items: List[Any] = []
    
    def enfileirar(self, item: Any):
        """Adiciona item ao final"""
        self._items.append(item)
    
    def desenfileirar(self) -> Any:
        """Remove e retorna item do início"""
        if self.vazia():
            raise IndexError("Fila vazia")
        return self._items.pop(0)
    
    def frente(self) -> Any:
        """Retorna item do início sem remover"""
        if self.vazia():
            raise IndexError("Fila vazia")
        return self._items[0]
    
    def vazia(self) -> bool:
        """Verifica se fila está vazia"""
        return len(self._items) == 0
    
    def tamanho(self) -> int:
        """Retorna tamanho"""
        return len(self._items)
    
    def __len__(self) -> int:
        return len(self._items)
    
    def __repr__(self) -> str:
        return f"Fila({self._items})"


class FilaPrioridade:
    """Fila de prioridade usando heap"""
    
    def __init__(self):
        self._heap: List[Tuple[int, Any]] = []
        self._contador = 0
    
    def enfileirar(self, item: Any, prioridade: int = 0):
        """Adiciona item com prioridade"""
        heapq.heappush(self._heap, (prioridade, self._contador, item))
        self._contador += 1
    
    def desenfileirar(self) -> Any:
        """Remove e retorna item de maior prioridade"""
        if self.vazia():
            raise IndexError("Fila vazia")
        return heapq.heappop(self._heap)[2]
    
    def peek(self) -> Any:
        """Retorna item de maior prioridade sem remover"""
        if self.vazia():
            raise IndexError("Fila vazia")
        return self._heap[0][2]
    
    def vazia(self) -> bool:
        """Verifica se vazia"""
        return len(self._heap) == 0
    
    def tamanho(self) -> int:
        """Retorna tamanho"""
        return len(self._heap)
    
    def __len__(self) -> int:
        return len(self._heap)
    
    def __repr__(self) -> str:
        return f"FilaPrioridade({[item[2] for item in self._heap]})"


class Deque:
    """Deque (double-ended queue)"""
    
    def __init__(self):
        self._deque: _deque = _deque()
    
    def adicionar_esquerda(self, item: Any):
        """Adiciona ao início"""
        self._deque.appendleft(item)
    
    def adicionar_direita(self, item: Any):
        """Adiciona ao final"""
        self._deque.append(item)
    
    def remover_esquerda(self) -> Any:
        """Remove do início"""
        if self.vazia():
            raise IndexError("Deque vazio")
        return self._deque.popleft()
    
    def remover_direita(self) -> Any:
        """Remove do final"""
        if self.vazia():
            raise IndexError("Deque vazio")
        return self._deque.pop()
    
    def frente(self) -> Any:
        """Retorna primeiro elemento"""
        if self.vazia():
            raise IndexError("Deque vazio")
        return self._deque[0]
    
    def tras(self) -> Any:
        """Retorna último elemento"""
        if self.vazia():
            raise IndexError("Deque vazio")
        return self._deque[-1]
    
    def vazia(self) -> bool:
        return len(self._deque) == 0
    
    def tamanho(self) -> int:
        return len(self._deque)
    
    def __len__(self) -> int:
        return len(self._deque)
    
    def __repr__(self) -> str:
        return f"Deque({list(self._deque)})"


class ArvoreBinaria:
    """Árvore Binária"""
    
    class No:
        def __init__(self, valor: Any):
            self.valor = valor
            self.esquerda: Optional[ArvoreBinaria.No] = None
            self.direita: Optional[ArvoreBinaria.No] = None
    
    def __init__(self):
        self.raiz: Optional[ArvoreBinaria.No] = None
    
    def inserir(self, valor: Any):
        """Insere valor na árvore"""
        if self.raiz is None:
            self.raiz = self.No(valor)
        else:
            self._inserir_recursivo(self.raiz, valor)
    
    def _inserir_recursivo(self, no: No, valor: Any):
        if valor < no.valor:
            if no.esquerda is None:
                no.esquerda = self.No(valor)
            else:
                self._inserir_recursivo(no.esquerda, valor)
        else:
            if no.direita is None:
                no.direita = self.No(valor)
            else:
                self._inserir_recursivo(no.direita, valor)
    
    def buscar(self, valor: Any) -> bool:
        """Busca valor na árvore"""
        return self._buscar_recursivo(self.raiz, valor)
    
    def _buscar_recursivo(self, no: No, valor: Any) -> bool:
        if no is None:
            return False
        if valor == no.valor:
            return True
        if valor < no.valor:
            return self._buscar_recursivo(no.esquerda, valor)
        return self._buscar_recursivo(no.direita, valor)
    
    def em_ordem(self) -> List[Any]:
        """Percurso em ordem"""
        result = []
        self._em_ordem_recursivo(self.raiz, result)
        return result
    
    def _em_ordem_recursivo(self, no: No, result: List):
        if no:
            self._em_ordem_recursivo(no.esquerda, result)
            result.append(no.valor)
            self._em_ordem_recursivo(no.direita, result)
    
    def pre_ordem(self) -> List[Any]:
        """Percurso pré-ordem"""
        result = []
        self._pre_ordem_recursivo(self.raiz, result)
        return result
    
    def _pre_ordem_recursivo(self, no: No, result: List):
        if no:
            result.append(no.valor)
            self._pre_ordem_recursivo(no.esquerda, result)
            self._pre_ordem_recursivo(no.direita, result)
    
    def pos_ordem(self) -> List[Any]:
        """Percurso pós-ordem"""
        result = []
        self._pos_ordem_recursivo(self.raiz, result)
        return result
    
    def _pos_ordem_recursivo(self, no: No, result: List):
        if no:
            self._pos_ordem_recursivo(no.esquerda, result)
            self._pos_ordem_recursivo(no.direita, result)
            result.append(no.valor)


class HashMap:
    """Mapa hash (dicionário)"""
    
    def __init__(self, capacidade: int = 16):
        self._capacidade = capacidade
        self._tabela: List[List[Tuple[Any, Any]]] = [[] for _ in range(capacidade)]
        self._tamanho = 0
    
    def _hash(self, chave: Any) -> int:
        return hash(chave) % self._capacidade
    
    def put(self, chave: Any, valor: Any):
        """Adiciona par chave-valor"""
        indice = self._hash(chave)
        lista = self._tabela[indice]
        
        for i, (k, v) in enumerate(lista):
            if k == chave:
                lista[i] = (chave, valor)
                return
        
        lista.append((chave, valor))
        self._tamanho += 1
    
    def get(self, chave: Any, default: Any = None) -> Any:
        """Obtém valor por chave"""
        indice = self._hash(chave)
        lista = self._tabela[indice]
        
        for k, v in lista:
            if k == chave:
                return v
        
        return default
    
    def remove(self, chave: Any):
        """Remove par chave-valor"""
        indice = self._hash(chave)
        lista = self._tabela[indice]
        
        for i, (k, v) in enumerate(lista):
            if k == chave:
                del lista[i]
                self._tamanho -= 1
                return
    
    def contains(self, chave: Any) -> bool:
        """Verifica se chave existe"""
        return self.get(chave) is not None
    
    def keys(self) -> List[Any]:
        """Retorna todas as chaves"""
        result = []
        for lista in self._tabela:
            for k, v in lista:
                result.append(k)
        return result
    
    def values(self) -> List[Any]:
        """Retorna todos os valores"""
        result = []
        for lista in self._tabela:
            for k, v in lista:
                result.append(v)
        return result
    
    def items(self) -> List[Tuple[Any, Any]]:
        """Retorna todos os pares"""
        result = []
        for lista in self._tabela:
            for k, v in lista:
                result.append((k, v))
        return result
    
    def tamanho(self) -> int:
        return self._tamanho
    
    def __len__(self) -> int:
        return self._tamanho
    
    def __getitem__(self, chave: Any) -> Any:
        return self.get(chave)
    
    def __setitem__(self, chave: Any, valor: Any):
        self.put(chave, valor)
    
    def __contains__(self, chave: Any) -> bool:
        return self.contains(chave)


class HeapMinimo:
    """Heap de mínimo"""
    
    def __init__(self):
        self._heap: List[Any] = []
    
    def push(self, item: Any):
        """Insere item"""
        heapq.heappush(self._heap, item)
    
    def pop(self) -> Any:
        """Remove menor item"""
        if self.vazio():
            raise IndexError("Heap vazio")
        return heapq.heappop(self._heap)
    
    def peek(self) -> Any:
        """Retorna menor sem remover"""
        if self.vazio():
            raise IndexError("Heap vazio")
        return self._heap[0]
    
    def vazio(self) -> bool:
        return len(self._heap) == 0
    
    def tamanho(self) -> int:
        return len(self._heap)
    
    def __len__(self) -> int:
        return len(self._heap)
    
    def __repr__(self) -> str:
        return f"HeapMinimo({self._heap})"


class HeapMaximo:
    """Heap de máximo"""
    
    def __init__(self):
        self._heap: List[Any] = []
    
    def push(self, item: Any):
        """Insere item"""
        heapq.heappush(self._heap, -item)
    
    def pop(self) -> Any:
        """Remove maior item"""
        if self.vazio():
            raise IndexError("Heap vazio")
        return -heapq.heappop(self._heap)
    
    def peek(self) -> Any:
        """Retorna maior sem remover"""
        if self.vazio():
            raise IndexError("Heap vazio")
        return -self._heap[0]
    
    def vazio(self) -> bool:
        return len(self._heap) == 0
    
    def tamanho(self) -> int:
        return len(self._heap)
    
    def __len__(self) -> int:
        return len(self._heap)


class Conjunto:
    """Conjunto (Set) com operações avançadas"""
    
    def __init__(self, itens: List[Any] = None):
        self._itens = set(itens) if itens else set()
    
    def adicionar(self, item: Any):
        """Adiciona item"""
        self._itens.add(item)
    
    def remover(self, item: Any):
        """Remove item"""
        self._itens.discard(item)
    
    def contains(self, item: Any) -> bool:
        """Verifica se contém"""
        return item in self._itens
    
    def.uniao(self, outro: 'Conjunto') -> 'Conjunto':
        """União de conjuntos"""
        return Conjunto(list(self._itens.union(outro._itens)))
    
    def interseccao(self, outro: 'Conjunto') -> 'Conjunto':
        """Interseção de conjuntos"""
        return Conjunto(list(self._itens.intersection(outro._itens)))
    
    def diferenca(self, outro: 'Conjunto') -> 'Conjunto':
        """Diferença de conjuntos"""
        return Conjunto(list(self._itens.difference(outro._itens)))
    
    def subconjunto(self, outro: 'Conjunto') -> bool:
        """Verifica subconjunto"""
        return self._itens.issubset(outro._itens)
    
    def superconjunto(self, outro: 'Conjunto') -> bool:
        """Verifica superconjunto"""
        return self._itens.issuperset(outro._itens)
    
    def tamanho(self) -> int:
        return len(self._itens)
    
    def __len__(self) -> int:
        return len(self._itens)
    
    def __iter__(self) -> Iterator:
        return iter(self._itens)
    
    def __contains__(self, item: Any) -> bool:
        return item in self._itens


if __name__ == '__main__':
    print("=== Teste de Coleções ===")
    
    pilha = Pilha()
    pilha.push(1)
    pilha.push(2)
    print(f"Pilha: {pilha}")
    print(f"Pop: {pilha.pop()}")
    
    fila = Fila()
    fila.enfileirar(1)
    fila.enfileirar(2)
    print(f"Fila: {fila}")
    print(f"Dequeue: {fila.desenfileirar()}")
    
    heap = FilaPrioridade()
    heap.enfileirar("tarefa3", 3)
    heap.enfileirar("tarefa1", 1)
    heap.enfileirar("tarefa2", 2)
    print(f"Priority Queue: {heap}")
    print(f"Dequeue: {heap.desenfileirar()}")
    
    arvore = ArvoreBinaria()
    for v in [5, 3, 7, 1, 4, 6, 8]:
        arvore.inserir(v)
    print(f"Árvore em ordem: {arvore.em_ordem()}")
    print(f"Buscar 5: {arvore.buscar(5)}")
    
    mapa = HashMap()
    mapa["nome"] = "AegisX"
    mapa["versao"] = "2.0"
    print(f"HashMap: {mapa.get('nome')}")
