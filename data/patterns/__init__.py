# AegisX - Design Patterns
# Implementation of common design patterns

from typing import TypeVar, Generic, List, Optional, Callable, Any
from dataclasses import dataclass


T = TypeVar('T')


# ============================================================================
# CREATIONAL PATTERNS
# ============================================================================

class Singleton:
    """Singleton Pattern - Garante uma única instância"""
    
    _instancia = None
    
    @classmethod
    def obter_instancia(cls):
        if cls._instancia is None:
            cls._instancia = cls()
        return cls._instancia


class Fabrica(Generic[T]):
    """Factory Pattern - Cria objetos sem especificar classe exata"""
    
    def __init__(self):
        self._criadores = {}
    
    def registrar(self, tipo: str, criador: Callable):
        self._criadores[tipo] = criador
    
    def criar(self, tipo: str) -> Optional[T]:
        if tipo in self._criadores:
            return self._criadores[tipo]()
        return None


class Builder(Generic[T]):
    """Builder Pattern - Constrói objetos complexos passo a passo"""
    
    def __init__(self):
        self._produto = {}
    
    def com(self, propriedade: str, valor: Any) -> 'Builder[T]':
        self._produto[propriedade] = valor
        return self
    
    def construir(self) -> T:
        return self._produto


# ============================================================================
# STRUCTURAL PATTERNS
# ============================================================================

class Adaptador:
    """Adapter Pattern - Converte interface"""
    
    def __init__(self, objeto):
        self._objeto = objeto
    
    def __getattr__(self, nome):
        return getattr(self._objeto, nome)


class Decorador:
    """Decorator Pattern - Adiciona comportamento dinamicamente"""
    
    def __init__(self, componente):
        self._componente = componente
    
    def operacao(self):
        return self._componente.operacao()


class Proxy:
    """Proxy Pattern - Controla acesso a objeto"""
    
    def __init__(self, objeto_real):
        self._objeto_real = objeto_real
    
    def operacao(self):
        # Pré-processamento
        resultado = self._objeto_real.operacao()
        # Pós-processamento
        return resultado


# ============================================================================
# BEHAVIORAL PATTERNS
# ============================================================================

class Observador:
    """Observer Pattern - Notifica mudanças"""
    
    def __init__(self):
        self._observadores = []
    
    def adicionar_observador(self, callback: Callable):
        self._observadores.append(callback)
    
    def notificar(self, dados):
        for obs in self._observadores:
            obs(dados)


class Estrategia(Generic[T]):
    """Strategy Pattern - Troca algoritmos em tempo de execução"""
    
    def __init__(self, estrategia: Callable = None):
        self._estrategia = estrategia
    
    def definir_estrategia(self, estrategia: Callable):
        self._estrategia = estrategia
    
    def executar(self, dados: Any) -> T:
        if self._estrategia:
            return self._estrategia(dados)
        return None


class Comando:
    """Command Pattern - Encapsula requisição como objeto"""
    
    def __init__(self, receptor, acao: str):
        self._receptor = receptor
        self._acao = acao
    
    def executar(self):
        metodo = getattr(self._receptor, self._acao, None)
        if metodo:
            metodo()


class FabricaAbstrata(Generic[T]):
    """Abstract Factory Pattern - Cria famílias de objetos relacionados"""
    
    def criar_produto_a(self) -> T:
        raise NotImplementedError
    
    def criar_produto_b(self) -> T:
        raise NotImplementedError


# ============================================================================
# CONCURRENT PATTERNS
# ============================================================================

class PiscinaObjetos(Generic[T]):
    """Object Pool Pattern - Reutiliza objetos custosos"""
    
    def __init__(self, factory: Callable, tamanho: int = 10):
        self._factory = factory
        self._disponiveis: List[T] = [factory() for _ in range(tamanho)]
        self._em_uso: List[T] = []
    
    def adquirir(self) -> T:
        if self._disponiveis:
            obj = self._disponiveis.pop()
            self._em_uso.append(obj)
            return obj
        return self._factory()
    
    def liberar(self, obj: T):
        if obj in self._em_uso:
            self._em_uso.remove(obj)
            self._disponiveis.append(obj)


class Fachada:
    """Facade Pattern - Interface simplificada para subsistemas"""
    
    def __init__(self):
        self._subsistema_a = SubsistemaA()
        self._subsistema_b = SubsistemaB()
    
    def operacao_simples(self):
        self._subsistema_a.operacao_a()
        self._subsistema_b.operacao_b()


class SubsistemaA:
    def operacao_a(self):
        return "A"


class SubsistemaB:
    def operacao_b(self):
        return "B"


# Funções de conveniência
def criar_singleton():
    """Cria instância singleton"""
    return Singleton.obter_instancia()

def criar_fabrica():
    """Cria fábrica"""
    return Fabrica()

def criar_builder():
    """Cria builder"""
    return Builder()
