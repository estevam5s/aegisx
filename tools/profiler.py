"""
AegisX Profiler - Ferramenta de Análise de Performance
Profiling para código AegisX
"""

import time
import functools
import sys
import os
from typing import Any, Optional, List, Dict, Callable
from dataclasses import dataclass, field
from collections import defaultdict
from contextlib import contextmanager
import json
import hashlib


@dataclass
class FunctionStats:
    """Estatísticas de uma função"""
    nome: str
    arquivo: str
    chamada_count: int = 0
    tempo_total: float = 0.0
    tempo_minimo: float = float('inf')
    tempo_maximo: float = 0.0
    tempo_medio: float = 0.0
    filhos_tempo: float = 0.0
    linha_inicio: int = 0
    linha_fim: int = 0


@dataclass
class LineStats:
    """Estatísticas por linha"""
    arquivo: str
    linha: int
    hits: int = 0
    tempo_total: float = 0.0


@dataclass
class ProfileStats:
    """Estatísticas completas do profile"""
    tempo_total: float = 0.0
    tempo_gc: float = 0.0
    memoria_inicial: int = 0
    memoria_final: int = 0
    funcoes: Dict[str, FunctionStats] = field(default_factory=dict)
    linhas: Dict[str, List[LineStats]] = field(default_factory=dict)
    call_graph: Dict[str, List[str]] = field(default_factory=lambda: defaultdict(list))


class AegisProfiler:
    """
    Profiler para código AegisX
    """
    
    _instance: Optional['AegisProfiler'] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self._initialized = True
        self.enabled = False
        self.stats = ProfileStats()
        
        self._function_stack: List[str] = []
        self._start_time: float = 0
        self._line_counts: Dict[str, Dict[int, int]] = defaultdict(lambda: defaultdict(int))
        
        self._call_times: Dict[str, List[float]] = defaultdict(list)
    
    def start(self, name: str = "main"):
        """Inicia profiling"""
        self.enabled = True
        self.stats = ProfileStats()
        self._start_time = time.perf_counter()
        
        try:
            import tracemalloc
            tracemalloc.start()
            self.stats.memoria_inicial = tracemalloc.get_traced_memory()[0]
        except:
            pass
    
    def stop(self):
        """Para profiling"""
        if not self.enabled:
            return
        
        self.stats.tempo_total = time.perf_counter() - self._start_time
        
        try:
            import tracemalloc
            current, peak = tracemalloc.get_traced_memory()
            self.stats.memoria_final = current
            tracemalloc.stop()
        except:
            pass
        
        self._calculate_averages()
        self.enabled = False
    
    def _calculate_averages(self):
        """Calcula médias das estatísticas"""
        for func_stats in self.stats.funcoes.values():
            if func_stats.chamada_count > 0:
                func_stats.tempo_medio = func_stats.tempo_total / func_stats.chamada_count
    
    def record_function_call(self, nome: str, arquivo: str, 
                            tempo: float, linha: int = 0):
        """Registra chamada de função"""
        if not self.enabled:
            return
        
        if nome not in self.stats.funcoes:
            self.stats.funcoes[nome] = FunctionStats(
                nome=nome,
                arquivo=arquivo,
                linha_inicio=linha
            )
        
        stats = self.stats.funcoes[nome]
        stats.chamada_count += 1
        stats.tempo_total += tempo
        stats.tempo_minimo = min(stats.tempo_minimo, tempo)
        stats.tempo_maximo = max(stats.tempo_maximo, tempo)
    
    def record_line_execution(self, arquivo: str, linha: int, tempo: float = 0):
        """Registra execução de linha"""
        if not self.enabled:
            return
        
        key = f"{arquivo}:{linha}"
        if arquivo not in self.stats.linhas:
            self.stats.linhas[arquivo] = []
        
        lines = self.stats.linhas[arquivo]
        found = False
        for ls in lines:
            if ls.linha == linha:
                ls.hits += 1
                ls.tempo_total += tempo
                found = True
                break
        
        if not found:
            self.stats.linhas[arquivo].append(LineStats(arquivo, linha, 1, tempo))
    
    def record_call(self, caller: str, callee: str):
        """Registra chamada no grafo"""
        if not self.enabled:
            return
        self.stats.call_graph[caller].append(callee)
    
    def get_stats(self) -> ProfileStats:
        """Obtém estatísticas"""
        return self.stats
    
    def get_hot_path(self, top_n: int = 10) -> List[str]:
        """Obtém caminho mais executado"""
        funcs = sorted(
            self.stats.funcoes.values(),
            key=lambda f: f.tempo_total,
            reverse=True
        )
        return [f.nome for f in funcs[:top_n]]
    
    def get_top_functions(self, top_n: int = 10) -> List[FunctionStats]:
        """Obtém top N funções por tempo"""
        return sorted(
            self.stats.funcoes.values(),
            key=lambda f: f.tempo_total,
            reverse=True
        )[:top_n]
    
    def print_report(self, top_n: int = 20):
        """Imprime relatório de profiling"""
        print("\n" + "=" * 70)
        print("                    RELATÓRIO DE PROFILING")
        print("=" * 70)
        
        print(f"\nTempo total: {self.stats.tempo_total*1000:.2f} ms")
        
        if self.stats.memoria_final > 0:
            print(f"Memória: {self.stats.memoria_inicial/1024:.1f} KB -> "
                  f"{self.stats.memoria_final/1024:.1f} KB "
                  f"({self.stats.memoria_final/1024 - self.stats.memoria_inicial/1024:+.1f} KB)")
        
        print("\n" + "-" * 70)
        print("Top Funções por Tempo")
        print("-" * 70)
        print(f"{'Nome':<30} {'Chamadas':>10} {'Total(ms)':>12} {'Média(ms)':>12} {'Mín(ms)':>10} {'Máx(ms)':>10}")
        print("-" * 70)
        
        for func in self.get_top_functions(top_n):
            print(f"{func.nome:<30} {func.chamada_count:>10} "
                  f"{func.tempo_total*1000:>12.2f} {func.tempo_medio*1000:>12.4f} "
                  f"{func.tempo_minimo*1000:>10.4f} {func.tempo_maximo*1000:>10.4f}")
        
        print("\n" + "-" * 70)
        print("Hot Path (caminho mais executado)")
        print("-" * 70)
        hot_path = self.get_hot_path(5)
        print(" -> ".join(hot_path) if hot_path else "N/A")
        
        print("\n" + "=" * 70)
    
    def export_json(self, filename: str):
        """Exporta relatório para JSON"""
        data = {
            "tempo_total": self.stats.tempo_total,
            "memoria_inicial": self.stats.memoria_inicial,
            "memoria_final": self.stats.memoria_final,
            "funcoes": [
                {
                    "nome": f.nome,
                    "arquivo": f.arquivo,
                    "chamadas": f.chamada_count,
                    "tempo_total": f.tempo_total,
                    "tempo_medio": f.tempo_medio,
                    "tempo_minimo": f.tempo_minimo,
                    "tempo_maximo": f.tempo_maximo
                }
                for f in self.stats.funcoes.values()
            ],
            "hot_path": self.get_hot_path()
        }
        
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        
        print(f"Relatório exportado para: {filename}")


@contextmanager
def profile(name: str = "main"):
    """Context manager para profiling"""
    profiler = AegisProfiler()
    profiler.start(name)
    try:
        yield profiler
    finally:
        profiler.stop()
        profiler.print_report()


def profile_function(func: Callable) -> Callable:
    """Decorador para perfil de função"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        profiler = AegisProfiler()
        profiler.start(func.__name__)
        try:
            return func(*args, **kwargs)
        finally:
            profiler.stop()
            profiler.print_report()
    return wrapper


def profile_file(filename: str, output: Optional[str] = None):
    """Profile um arquivo AegisX"""
    profiler = AegisProfiler()
    profiler.start("file_execution")
    
    try:
        from executor import executar
        executar(filename)
    except Exception as e:
        print(f"Erro: {e}")
    finally:
        profiler.stop()
        profiler.print_report()
        
        if output:
            profiler.export_json(output)


if __name__ == '__main__':
    print("=== Teste do Profiler ===")
    
    @profile("teste_funcao")
    def funcao_lenta():
        total = 0
        for i in range(10000):
            total += i ** 2
        return total
    
    def outra_funcao():
        time.sleep(0.1)
        return funcao_lenta()
    
    with profile("outer"):
        for _ in range(3):
            outra_funcao()
    
    print("\nTeste completo!")
