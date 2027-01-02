"""
AegisX Garbage Collector - Mark & Sweep
Gerenciador de memória automático para a VM AegisX
"""

import sys
from typing import Any, Dict, Set, List, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import gc
import weakref


class GCObjectType(Enum):
    """Tipos de objetos gerenciados pelo GC"""
    LIST = "lista"
    DICT = "dicionario"
    TUPLE = "tupla"
    FUNCTION = "funcao"
    OBJECT = "objeto"
    STRING = "texto"
    CLOSURE = "closure"
    CUSTOM = "custom"


@dataclass
class GCObject:
    """Objeto gerenciado pelo garbage collector"""
    object_id: int
    tipo: GCObjectType
    value: Any
    refs: Set[int] = field(default_factory=set)
    size: int = 0
    marked: bool = False
    finalizer: Optional[Callable] = None
    
    def __post_init__(self):
        if self.size == 0:
            self.size = self._calculate_size()
    
    def _calculate_size(self) -> int:
        """Calcula tamanho aproximado do objeto"""
        try:
            if isinstance(self.value, dict):
                return sys.getsizeof(self.value) + sum(
                    sys.getsizeof(k) + sys.getsizeof(v) 
                    for k, v in self.value.items()
                )
            elif isinstance(self.value, (list, tuple)):
                return sys.getsizeof(self.value) + sum(
                    sys.getsizeof(item) for item in self.value
                )
            elif isinstance(self.value, str):
                return sys.getsizeof(self.value)
            else:
                return sys.getsizeof(self.value)
        except:
            return 64


@dataclass
class GCStats:
    """Estatísticas do garbage collector"""
    total_collections: int = 0
    total_collected: int = 0
    total_allocated: int = 0
    bytes_allocated: int = 0
    bytes_freed: int = 0
    max_heap_size: int = 0
    collection_time: float = 0.0


class GarbageCollector:
    """
    Garbage Collector Mark & Sweep para AegisX
    """
    
    _object_id_counter = 0
    _instance: Optional['GarbageCollector'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._initialized = True
        self.heap: Dict[int, GCObject] = {}
        self.root_set: Set[int] = set()
        self.stats = GCStats()
        
        self.threshold = 1024 * 1024  # 1MB default
        self.enabled = True
        self.debug = False
        
        self._object_id_counter = 0
    
    def allocate(self, value: Any, tipo: GCObjectType = GCObjectType.CUSTOM,
                 finalizer: Optional[Callable] = None) -> int:
        """Aloca um novo objeto no heap"""
        if not self.enabled:
            return -1
        
        self._object_id_counter += 1
        obj_id = self._object_id_counter
        
        gc_obj = GCObject(
            object_id=obj_id,
            tipo=tipo,
            value=value,
            finalizer=finalizer
        )
        
        self.heap[obj_id] = gc_obj
        self.stats.total_allocated += 1
        self.stats.bytes_allocated += gc_obj.size
        
        if self.stats.bytes_allocated > self.stats.max_heap_size:
            self.stats.max_heap_size = self.stats.bytes_allocated
        
        if self.stats.bytes_allocated > self.threshold:
            self.collect()
        
        return obj_id
    
    def deallocate(self, obj_id: int) -> bool:
        """Desaloca um objeto"""
        if obj_id in self.heap:
            obj = self.heap[obj_id]
            self.stats.bytes_freed += obj.size
            del self.heap[obj_id]
            self.stats.total_collected += 1
            return True
        return False
    
    def add_root(self, obj_id: int):
        """Adiciona objeto ao root set"""
        self.root_set.add(obj_id)
    
    def remove_root(self, obj_id: int):
        """Remove objeto do root set"""
        self.root_set.discard(obj_id)
    
    def add_reference(self, from_id: int, to_id: int):
        """Adiciona referência entre objetos"""
        if from_id in self.heap and to_id in self.heap:
            self.heap[from_id].refs.add(to_id)
    
    def remove_reference(self, from_id: int, to_id: int):
        """Remove referência entre objetos"""
        if from_id in self.heap:
            self.heap[from_id].refs.discard(to_id)
    
    def get_object(self, obj_id: int) -> Optional[GCObject]:
        """Obtém objeto por ID"""
        return self.heap.get(obj_id)
    
    def get_value(self, obj_id: int) -> Any:
        """Obtém valor do objeto"""
        obj = self.heap.get(obj_id)
        return obj.value if obj else None
    
    def collect(self) -> int:
        """
        Executa o ciclo completo de garbage collection (Mark & Sweep)
        Retorna número de objetos coletados
        """
        if not self.enabled:
            return 0
        
        import time
        start_time = time.time()
        
        collected = 0
        
        self._mark()
        collected = self._sweep()
        
        self.stats.total_collections += 1
        self.stats.collection_time += time.time() - start_time
        
        if self.debug:
            print(f"[GC] Coleção #{self.stats.total_collections}: "
                  f"{collected} objetos coletados, "
                  f"{self.stats.bytes_allocated} bytes em uso")
        
        return collected
    
    def _mark(self):
        """Fase Mark - marca todos os objetos alcançáveis"""
        stack = list(self.root_set)
        visited = set()
        
        while stack:
            obj_id = stack.pop()
            
            if obj_id in visited:
                continue
            visited.add(obj_id)
            
            obj = self.heap.get(obj_id)
            if obj:
                obj.marked = True
                
                if isinstance(obj.value, dict):
                    for k, v in obj.value.items():
                        kid = self._get_object_id(k)
                        vid = self._get_object_id(v)
                        if kid and kid not in visited:
                            stack.append(kid)
                        if vid and vid not in visited:
                            stack.append(vid)
                
                elif isinstance(obj.value, (list, tuple)):
                    for item in obj.value:
                        iid = self._get_object_id(item)
                        if iid and iid not in visited:
                            stack.append(iid)
                
                for ref_id in obj.refs:
                    if ref_id not in visited:
                        stack.append(ref_id)
    
    def _sweep(self) -> int:
        """Fase Sweep - remove objetos não marcados"""
        to_remove = []
        
        for obj_id, obj in self.heap.items():
            if not obj.marked:
                to_remove.append(obj_id)
        
        for obj_id in to_remove:
            obj = self.heap[obj_id]
            
            if obj.finalizer:
                try:
                    obj.finalizer(obj.value)
                except Exception as e:
                    if self.debug:
                        print(f"[GC] Erro no finalizer: {e}")
            
            self.stats.bytes_freed += obj.size
            del self.heap[obj_id]
            self.stats.total_collected += 1
        
        return len(to_remove)
    
    def _get_object_id(self, value: Any) -> Optional[int]:
        """Obtém ID do objeto a partir do valor (heurística)"""
        if isinstance(value, str):
            for obj_id, obj in self.heap.items():
                if obj.value is value:
                    return obj_id
        elif isinstance(value, (list, dict, tuple)):
            for obj_id, obj in self.heap.items():
                if obj.value is value:
                    return obj_id
        return None
    
    def compact(self):
        """Compacta o heap (opcional - reduz fragmentação)"""
        pass
    
    def get_stats(self) -> GCStats:
        """Retorna estatísticas do GC"""
        return self.stats
    
    def set_threshold(self, bytes_threshold: int):
        """Define threshold para coleta automática"""
        self.threshold = bytes_threshold
    
    def enable(self):
        """Habilita o GC"""
        self.enabled = True
    
    def disable(self):
        """Desabilita o GC"""
        self.enabled = False
    
    def __del__(self):
        """Destrutor - garante coleta final"""
        self.collect()


def create_gc() -> GarbageCollector:
    """Factory function para criar GC"""
    return GarbageCollector()


def get_gc() -> GarbageCollector:
    """Obtém instância singleton do GC"""
    return GarbageCollector()


if __name__ == '__main__':
    gc_instance = GarbageCollector()
    
    print("=== Teste do Garbage Collector ===")
    
    lista_id = gc_instance.allocate([1, 2, 3], GCObjectType.LIST)
    gc_instance.add_root(lista_id)
    
    dict_id = gc_instance.allocate({"a": 1, "b": 2}, GCObjectType.DICT)
    gc_instance.add_root(dict_id)
    
    print(f"Lista alocada com ID: {lista_id}")
    print(f"Dicionário alocada com ID: {dict_id}")
    print(f"Bytes alocados: {gc_instance.stats.bytes_allocated}")
    
    gc_instance.remove_root(lista_id)
    gc_instance.collect()
    
    print(f"Após coleta: {len(gc_instance.heap)} objetos")
    print(f"Bytes freed: {gc_instance.stats.bytes_freed}")
    print(f"Total coletado: {gc_instance.stats.total_collected}")
