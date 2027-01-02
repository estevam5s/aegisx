# AegisX - Benchmarks
# Performance testing for AegisX

import time
from typing import Callable, Dict, List, Any


class Benchmark:
    """Sistema de benchmarks"""
    
    def __init__(self):
        self.resultados = {}
    
    def executar(self, nome: str, funcao: Callable, iteracoes: int = 1000) -> Dict:
        """Executa benchmark"""
        inicio = time.time()
        
        for _ in range(iteracoes):
            funcao()
        
        fim = time.time()
        duracao = fim - inicio
        
        resultado = {
            'nome': nome,
            'iteracoes': iteracoes,
            'tempo_total': duracao,
            'tempo_medio': duracao / iteracoes,
            'operacoes_por_segundo': iteracoes / duracao
        }
        
        self.resultados[nome] = resultado
        return resultado
    
    def comparar(self) -> List[Dict]:
        """Compara resultados"""
        return sorted(self.resultados.values(), key=lambda x: x['tempo_medio'])
    
    def relatorio(self) -> str:
        """Gera relatório"""
        linhas = ["=== BENCHMARKS ===", ""]
        
        for nome, res in self.resultados.items():
            linhas.append(f"{nome}:")
            linhas.append(f"  Iteracoes: {res['iteracoes']}")
            linhas.append(f"  Tempo medio: {res['tempo_medio']*1000:.4f} ms")
            linhas.append(f"  Ops/segundo: {res['operacoes_por_segundo']:.2f}")
            linhas.append("")
        
        return "\n".join(linhas)


# Benchmarks de estruturas de dados
def benchmark_lista(iteracoes: int = 10000):
    """Benchmark de lista"""
    lista = []
    for i in range(iteracoes):
        lista.append(i)
    return lista

def benchmark_dicionario(iteracoes: int = 10000):
    """Benchmark de dicionario"""
    dicionario = {}
    for i in range(iteracoes):
        dicionario[f"chave_{i}"] = i
    return dicionario

def benchmark_string_concat(iteracoes: int = 10000):
    """Benchmark de concatenação de strings"""
    resultado = ""
    for i in range(iteracoes):
        resultado += "a"
    return resultado


# Benchmarks de operações
def benchmark_loop(iteracoes: int = 100000):
    """Benchmark de loop"""
    soma = 0
    for i in range(iteracoes):
        soma += i
    return soma

def benchmark_recursao(profundidade: int = 1000):
    """Benchmark de recursão"""
    def fib(n):
        if n <= 1:
            return n
        return fib(n-1) + fib(n-2)
    return fib(profundidade)


# Executar benchmarks
def executar_todos():
    """Executa todos os benchmarks"""
    bm = Benchmark()
    
    print("Executando benchmarks...")
    
    bm.executar("Lista push", lambda: benchmark_lista(1000))
    bm.executar("Dicionario insert", lambda: benchmark_dicionario(1000))
    bm.executar("Loop", lambda: benchmark_loop(10000))
    
    print(bm.relatorio())


if __name__ == '__main__':
    executar_todos()
