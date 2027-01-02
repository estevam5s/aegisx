"""
AegisX Standard Library - Math Module
Funções matemáticas
"""

import math
import random
import statistics
from typing import List, Tuple


def absoluto(valor: float) -> float:
    """Valor absoluto"""
    return abs(valor)


def raiz_quadrada(valor: float) -> float:
    """Raiz quadrada"""
    return math.sqrt(valor)


def potencia(base: float, expoente: float) -> float:
    """Potenciação"""
    return math.pow(base, expoente)


def logaritmo(valor: float, base: float = None) -> float:
    """Logaritmo"""
    if base is None:
        return math.log(valor)
    return math.log(valor, base)


def exponencial(valor: float) -> float:
    """e^x"""
    return math.exp(valor)


def seno(angulo: float) -> float:
    """Seno (em radianos)"""
    return math.sin(angulo)


def cosseno(angulo: float) -> float:
    """Cosseno (em radianos)"""
    return math.cos(angulo)


def tangente(angulo: float) -> float:
    """Tangente (em radianos)"""
    return math.tan(angulo)


def arco_seno(valor: float) -> float:
    """Arco seno"""
    return math.asin(valor)


def arco_cosseno(valor: float) -> float:
    """Arco cosseno"""
    return math.acos(valor)


def arco_tangente(valor: float) -> float:
    """Arco tangente"""
    return math.atan(valor)


def graus_para_radianos(graus: float) -> float:
    """Converte graus para radianos"""
    return math.radians(graus)


def radianos_para_graus(radianos: float) -> float:
    """Converte radianos para graus"""
    return math.degrees(radianos)


def piso(valor: float) -> float:
    """Arredonda para baixo"""
    return math.floor(valor)


def teto(valor: float) -> float:
    """Arredonda para cima"""
    return math.ceil(valor)


def arredondar(valor: float, casas: int = 0) -> float:
    """Arredonda valor"""
    return round(valor, casas)


def truncate(valor: float) -> int:
    """Trunca valor decimal"""
    return int(valor)


def fatorial(n: int) -> int:
    """Fatorial"""
    return math.factorial(n)


def mdc(a: int, b: int) -> int:
    """Máximo divisor comum"""
    return math.gcd(a, b)


def mmc(a: int, b: int) -> int:
    """Mínimo múltiplo comum"""
    return abs(a * b) // mdc(a, b)


def primo(n: int) -> bool:
    """Verifica se é primo"""
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    for i in range(3, int(n**0.5) + 1, 2):
        if n % i == 0:
            return False
    return True


def primos_ate(n: int) -> List[int]:
    """Lista primos até n"""
    return [i for i in range(2, n+1) if primo(i)]


def fibonacci(n: int) -> List[int]:
    """Sequência de Fibonacci"""
    if n <= 0:
        return []
    fib = [0, 1]
    while len(fib) < n:
        fib.append(fib[-1] + fib[-2])
    return fib[:n]


def combinacao(n: int, k: int) -> int:
    """Combinação nCk"""
    return math.comb(n, k)


def permutacao(n: int, k: int) -> int:
    """Permutação nPk"""
    return math.perm(n, k)


def aleatorio() -> float:
    """Número aleatório entre 0 e 1"""
    return random.random()


def aleatorio_inteiro(minimo: int, maximo: int) -> int:
    """Inteiro aleatório"""
    return random.randint(minimo, maximo)


def aleatorio_float(minimo: float, maximo: float) -> float:
    """Float aleatório"""
    return random.uniform(minimo, maximo)


def escolha(lista: list):
    """Escolhe elemento aleatório"""
    return random.choice(lista)


def embaralhar(lista: list):
    """Embaralha lista"""
    random.shuffle(lista)
    return lista


def media(valores: List[float]) -> float:
    """Média aritmética"""
    return statistics.mean(valores)


def mediana(valores: List[float]) -> float:
    """Mediana"""
    return statistics.median(valores)


def moda(valores: List[float]) -> float:
    """Moda"""
    try:
        return statistics.mode(valores)
    except:
        return None


def variancia(valores: List[float]) -> float:
    """Variância"""
    return statistics.variance(valores)


def desvio_padrao(valores: List[float]) -> float:
    """Desvio padrão"""
    return statistics.stdev(valores)


def covariancia(x: List[float], y: List[float]) -> float:
    """Covariância"""
    return statistics.covariance(x, y)


def correlacao(x: List[float], y: List[float]) -> float:
    """Correlação de Pearson"""
    return statistics.correlation(x, y)


class Vetor:
    """Classe Vetor para operações vetoriais"""
    
    def __init__(self, componentes: List[float]):
        self.componentes = componentes
    
    def __add__(self, outro: 'Vetor') -> 'Vetor':
        if len(self.componentes) != len(outro.componentes):
            raise ValueError("Vetores de tamanhos diferentes")
        return Vetor([a + b for a, b in zip(self.componentes, outro.componentes)])
    
    def __sub__(self, outro: 'Vetor') -> 'Vetor':
        if len(self.componentes) != len(outro.componentes):
            raise ValueError("Vetores de tamanhos diferentes")
        return Vetor([a - b for a, b in zip(self.componentes, outro.componentes)])
    
    def __mul__(self, escalar: float) -> 'Vetor':
        return Vetor([c * escalar for c in self.componentes])
    
    def __truediv__(self, escalar: float) -> 'Vetor':
        return Vetor([c / escalar for c in self.componentes])
    
    def magnitude(self) -> float:
        return math.sqrt(sum(c**2 for c in self.componentes))
    
    def normalizar(self) -> 'Vetor':
        mag = self.magnitude()
        if mag == 0:
            return Vetor([0] * len(self.componentes))
        return self / mag
    
    def produto_escalar(self, outro: 'Vetor') -> float:
        return sum(a * b for a, b in zip(self.componentes, outro.componentes))
    
    def produto_vetorial(self, outro: 'Vetor') -> 'Vetor':
        if len(self.componentes) != 3 or len(outro.componentes) != 3:
            raise ValueError("Produto vetorial requer vetores 3D")
        a, b, c = self.componentes
        d, e, f = outro.componentes
        return Vetor([b*f - c*e, c*d - a*f, a*e - b*d])


class Matriz:
    """Classe Matriz"""
    
    def __init__(self, dados: List[List[float]]):
        self.dados = dados
        self.linhas = len(dados)
        self.colunas = len(dados[0]) if dados else 0
    
    def __add__(self, outra: 'Matriz') -> 'Matriz':
        if self.linhas != outra.linhas or self.colunas != outra.colunas:
            raise ValueError("Matrizes incompatíveis")
        return Matriz([
            [a + b for a, b in zip(linha1, linha2)]
            for linha1, linha2 in zip(self.dados, outra.dados)
        ])
    
    def __mul__(self, outra: 'Matriz') -> 'Matriz':
        if self.colunas != outra.linhas:
            raise ValueError("Matrizes incompatíveis para multiplicação")
        resultado = []
        for i in range(self.linhas):
            linha = []
            for j in range(outra.colunas):
                valor = sum(
                    self.dados[i][k] * outra.dados[k][j]
                    for k in range(self.colunas)
                )
                linha.append(valor)
            resultado.append(linha)
        return Matriz(resultado)
    
    def transposta(self) -> 'Matriz':
        return Matriz([
            [self.dados[i][j] for i in range(self.linhas)]
            for j in range(self.colunas)
        ])
    
    def determinante(self) -> float:
        if self.linhas != self.colunas:
            raise ValueError("Matriz não é quadrada")
        return self._det(self.dados)
    
    def _det(self, matriz: List[List[float]]) -> float:
        n = len(matriz)
        if n == 1:
            return matriz[0][0]
        if n == 2:
            return matriz[0][0] * matriz[1][1] - matriz[0][1] * matriz[1][0]
        
        det = 0
        for j in range(n):
            submatriz = [linha[:j] + linha[j+1:] for linha in matriz[1:]]
            det += ((-1) ** j) * matriz[0][j] * self._det(submatriz)
        return det


if __name__ == '__main__':
    print("=== Teste de Matemática ===")
    
    print(f"sqrt(16) = {raiz_quadrada(16)}")
    print(f"fatorial(5) = {fatorial(5)}")
    print(f"primo(17) = {primo(17)}")
    print(f"fibonacci(10) = {fibonacci(10)}")
    print(f"media([1,2,3,4,5]) = {media([1,2,3,4,5])}")
    
    v1 = Vetor([1, 2, 3])
    v2 = Vetor([4, 5, 6])
    print(f"v1 . v2 = {v1.produto_escalar(v2)}")
