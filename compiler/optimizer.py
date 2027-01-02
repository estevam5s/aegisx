"""
AegisX Optimizer - Otimizador de Código
Aplica otimizações ao código intermediário
"""

from typing import List, Dict, Any
from dataclasses import dataclass

from compiler.parser import (
    Programa, ASTNode, Literal, Identificador, ExpressaoBinaria,
    ExpressaoUnaria, DeclaracaoVariavel, DeclaracaoFuncao,
    Se, Para, Enquanto, ParaCada, Escolha, Retornar, ChamadaFuncao,
    DeclaracaoFuncao
)


@dataclass
class EstatisticasOtimizacao:
    """Estatísticas de otimização aplicada"""
    folds_constante: int = 0
    dead_codes_eliminadas: int = 0
    expressoes_redundantes: int = 0
    
    def total(self):
        return self.folds_constante + self.dead_codes_eliminadas + self.expressoes_redundantes


class Optimizer:
    """
    Otimizador de código AegisX
    Aplica otimizações como constant folding, dead code elimination, etc.
    """
    
    def __init__(self):
        self.estatisticas = EstatisticasOtimizacao()
        self.optimizacoes_aplicadas: List[str] = []
        
    def optimize(self, ast: Programa) -> Programa:
        """Otimiza a AST"""
        
        # Otimizar cada declaração
        declaracoes_otimizadas = []
        for decl in ast.declaracoes:
            decl = self._otimizar_declaracao(decl)
            declaracoes_otimizadas.append(decl)
        
        ast.declaracoes = declaracoes_otimizadas
        
        return ast
    
    def _otimizar_declaracao(self, decl: ASTNode) -> ASTNode:
        """Otimiza uma declaração"""
        
        if isinstance(decl, DeclaracaoVariavel):
            return self._otimizar_declaracao_variavel(decl)
        
        if isinstance(decl, DeclaracaoFuncao):
            return self._otimizar_declaracao_funcao(decl)
        
        if isinstance(decl, Se):
            return self._otimizar_se(decl)
        
        if isinstance(decl, Para):
            return self._otimizar_para(decl)
        
        if isinstance(decl, Enquanto):
            return self._otimizar_enquanto(decl)
        
        if isinstance(decl, ParaCada):
            return self._otimizar_para_cada(decl)
        
        if isinstance(decl, Escolha):
            return self._otimizar_escolha(decl)
        
        if isinstance(decl, Retornar):
            return self._otimizar_retornar(decl)
        
        return decl
    
    def _otimizar_declaracao_variavel(self, decl: DeclaracaoVariavel) -> DeclaracaoVariavel:
        """Otimiza declaração de variável"""
        
        if decl.valor:
            decl.valor = self._otimizar_expressao(decl.valor)
        
        return decl
    
    def _otimizar_declaracao_funcao(self, decl: DeclaracaoFuncao) -> DeclaracaoFuncao:
        """Otimiza declaração de função"""
        
        # Otimizar corpo
        corpo_otimizado = []
        for stmt in decl.corpo:
            stmt = self._otimizar_declaracao(stmt)
            corpo_otimizado.append(stmt)
        
        decl.corpo = corpo_otimizado
        
        return decl
    
    def _otimizar_se(self, node: Se) -> Se:
        """Otimiza estrutura se"""
        
        node.condicao = self._otimizar_expressao(node.condicao)
        
        # Constant folding na condição
        condicao = self._avaliar_expressao(node.condicao)
        
        if condicao is not None:
            # Condição constante
            if condicao:
                self.optimizacoes_aplicadas.append("Se com condição constante (verdadeiro)")
                return Se(
                    condicao=Literal(valor=True, tipo='booleano'),
                    entao=node.entao,
                    senaose=[],
                    senao=[],
                    linha=node.linha,
                    coluna=node.coluna
                )
            else:
                self.optimizacoes_aplicadas.append("Se com condição constante (falso)")
                if node.senao:
                    return Se(
                        condicao=Literal(valor=False, tipo='booleano'),
                        entao=[],
                        senaose=[],
                        senao=node.senao,
                        linha=node.linha,
                        coluna=node.coluna
                    )
                else:
                    return Se(
                        condicao=Literal(valor=False, tipo='booleano'),
                        entao=[],
                        senaose=[],
                        senao=[],
                        linha=node.linha,
                        coluna=node.coluna
                    )
        
        # Otimizar branches
        node.entao = [self._otimizar_declaracao(s) for s in node.entao]
        node.senao = [self._otimizar_declaracao(s) for s in node.senao]
        
        return node
    
    def _otimizar_para(self, node: Para) -> Para:
        """Otimiza estrutura para"""
        
        if node.inicializacao:
            node.inicializacao = self._otimizar_declaracao(node.inicializacao)
        
        if node.condicao:
            node.condicao = self._otimizar_expressao(node.condicao)
            
            # Verificar se condição é falsa
            condicao = self._avaliar_expressao(node.condicao)
            if condicao is False:
                self.optimizacoes_aplicadas.append("Loop para com condição falsa")
                # Retornar apenas inicialização
                return node.inicializacao
        
        if node.atualizacao:
            node.atualizacao = self._otimizar_expressao(node.atualizacao)
        
        node.corpo = [self._otimizar_declaracao(s) for s in node.corpo]
        
        return node
    
    def _otimizar_enquanto(self, node: Enquanto) -> Enquanto:
        """Otimiza estrutura enquanto"""
        
        node.condicao = self._otimizar_expressao(node.condicao)
        
        # Verificar se condição é falsa
        condicao = self._avaliar_expressao(node.condicao)
        if condicao is False:
            self.optimizacoes_aplicadas.append("Loop enquanto com condição falsa")
            # Loop nunca executa
            return node.condicao
        
        node.corpo = [self._otimizar_declaracao(s) for s in node.corpo]
        
        return node
    
    def _otimizar_para_cada(self, node: ParaCada) -> ParaCada:
        """Otimiza estrutura paraCada"""
        
        node.iteravel = self._otimizar_expressao(node.iteravel)
        
        # Verificar se iterável é vazio
        if isinstance(node.iteravel, Literal):
            if isinstance(node.iteravel.valor, (list, tuple, str)) and len(node.iteravel.valor) == 0:
                self.optimizacoes_aplicadas.append("paraCada com iterável vazio")
                return Literal(valor=None, tipo='vazio')
        
        node.corpo = [self._otimizar_declaracao(s) for s in node.corpo]
        
        return node
    
    def _otimizar_escolha(self, node: Escolha) -> Escolha:
        """Otimiza estrutura escolha"""
        
        node.expressao = self._otimizar_expressao(node.expressao)
        
        return node
    
    def _otimizar_retornar(self, node: Retornar) -> Retornar:
        """Otimiza comando retornar"""
        
        if node.valor:
            node.valor = self._otimizar_expressao(node.valor)
            
            # Constant folding no valor de retorno
            valor = self._avaliar_expressao(node.valor)
            if valor is not None:
                node.valor = Literal(valor=valor, tipo=typeof(valor))
                self.estatisticas.folds_constante += 1
        
        return node
    
    def _otimizar_expressao(self, expr: ASTNode) -> ASTNode:
        """Otimiza uma expressão"""
        
        if expr is None:
            return expr
        
        if isinstance(expr, Literal):
            return expr
        
        if isinstance(expr, Identificador):
            return expr
        
        if isinstance(expr, ExpressaoBinaria):
            return self._otimizar_expressao_binaria(expr)
        
        if isinstance(expr, ExpressaoUnaria):
            return self._otimizar_expressao_unaria(expr)
        
        if isinstance(expr, ChamadaFuncao):
            return self._otimizar_chamada_funcao(expr)
        
        return expr
    
    def _otimizar_expressao_binaria(self, expr: ExpressaoBinaria) -> ASTNode:
        """Otimiza expressão binária (constant folding)"""
        
        expr.esquerda = self._otimizar_expressao(expr.esquerda)
        expr.direita = self._otimizar_expressao(expr.direita)
        
        # Tentar avaliar expressão
        resultado = self._avaliar_expressao(expr)
        
        if resultado is not None:
            self.estatisticas.folds_constante += 1
            return Literal(valor=resultado, tipo=typeof(resultado))
        
        # Otimizações algébricas
        if expr.operador == '+':
            # x + 0 = x
            if isinstance(expr.direita, Literal) and expr.direita.valor == 0:
                self.optimizacoes_aplicadas.append("x + 0 -> x")
                return expr.esquerda
            if isinstance(expr.esquerda, Literal) and expr.esquerda.valor == 0:
                self.optimizacoes_aplicadas.append("0 + x -> x")
                return expr.direita
        
        if expr.operador == '*':
            # x * 1 = x
            if isinstance(expr.direita, Literal) and expr.direita.valor == 1:
                self.optimizacoes_aplicadas.append("x * 1 -> x")
                return expr.esquerda
            if isinstance(expr.esquerda, Literal) and expr.esquerda.valor == 1:
                self.optimizacoes_aplicadas.append("1 * x -> x")
                return expr.direita
            # x * 0 = 0
            if isinstance(expr.direita, Literal) and expr.direita.valor == 0:
                self.optimizacoes_aplicadas.append("x * 0 -> 0")
                return Literal(valor=0, tipo='inteiro')
            if isinstance(expr.esquerda, Literal) and expr.esquerda.valor == 0:
                self.optimizacoes_aplicadas.append("0 * x -> 0")
                return Literal(valor=0, tipo='inteiro')
        
        if expr.operador == '-':
            # x - 0 = x
            if isinstance(expr.direita, Literal) and expr.direita.valor == 0:
                self.optimizacoes_aplicadas.append("x - 0 -> x")
                return expr.esquerda
        
        if expr.operador == '/':
            # x / 1 = x
            if isinstance(expr.direita, Literal) and expr.direita.valor == 1:
                self.optimizacoes_aplicadas.append("x / 1 -> x")
                return expr.esquerda
        
        return expr
    
    def _otimizar_expressao_unaria(self, expr: ExpressaoUnaria) -> ASTNode:
        """Otimiza expressão unária"""
        
        expr.operando = self._otimizar_expressao(expr.operando)
        
        # Tentar avaliar
        resultado = self._avaliar_expressao(expr)
        
        if resultado is not None:
            self.estatisticas.folds_constante += 1
            return Literal(valor=resultado, tipo=typeof(resultado))
        
        return expr
    
    def _otimizar_chamada_funcao(self, call: ChamadaFuncao) -> ChamadaFuncao:
        """Otimiza chamada de função"""
        
        call.nome = self._otimizar_expressao(call.nome)
        
        # Otimizar argumentos
        argumentos_otimizados = []
        for arg in call.argumentos:
            arg = self._otimizar_expressao(arg)
            argumentos_otimizados.append(arg)
        
        call.argumentos = argumentos_otimizados
        
        # Detectar funções puras com argumentos constantes
        if isinstance(call.nome, Identificador):
            nome_funcao = call.nome.nome
            
            # Funções matemáticas puras
            funcoes_puras = {
                'abs': abs,
                'max': max,
                'min': min,
                'len': len,
                'ord': ord,
                'chr': chr,
            }
            
            if nome_funcao in funcoes_puras:
                try:
                    args = [arg.valor for arg in call.argumentos if isinstance(arg, Literal)]
                    if len(args) == len(call.argumentos):
                        resultado = funcoes_puras[nome_funcao](*args)
                        self.estatisticas.folds_constante += 1
                        return Literal(valor=resultado, tipo=typeof(resultado))
                except:
                    pass
        
        return call
    
    def _avaliar_expressao(self, expr: ASTNode) -> Any:
        """Tenta avaliar uma expressão constante"""
        
        if expr is None:
            return None
        
        if isinstance(expr, Literal):
            return expr.valor
        
        if isinstance(expr, ExpressaoBinaria):
            return self._avaliar_expressao_binaria(expr)
        
        if isinstance(expr, ExpressaoUnaria):
            return self._avaliar_expressao_unaria(expr)
        
        return None
    
    def _avaliar_expressao_binaria(self, expr: ExpressaoBinaria) -> Any:
        """Avalia expressão binária constante"""
        
        esq = self._avaliar_expressao(expr.esquerda)
        dir = self._avaliar_expressao(expr.direita)
        
        if esq is None or dir is None:
            return None
        
        try:
            if expr.operador == '+':
                return esq + dir
            elif expr.operador == '-':
                return esq - dir
            elif expr.operador == '*':
                return esq * dir
            elif expr.operador == '/':
                return esq / dir
            elif expr.operador == '%':
                return esq % dir
            elif expr.operador == '==':
                return esq == dir
            elif expr.operador == '!=':
                return esq != dir
            elif expr.operador == '>':
                return esq > dir
            elif expr.operador == '<':
                return esq < dir
            elif expr.operador == '>=':
                return esq >= dir
            elif expr.operador == '<=':
                return esq <= dir
            elif expr.operador == 'e':
                return esq and dir
            elif expr.operador == 'ou':
                return esq or dir
        except:
            pass
        
        return None
    
    def _avaliar_expressao_unaria(self, expr: ExpressaoUnaria) -> Any:
        """Avalia expressão unária constante"""
        
        op = self._avaliar_expressao(expr.operando)
        
        if op is None:
            return None
        
        try:
            if expr.operador == '-':
                return -op
            elif expr.operador == '+':
                return +op
            elif expr.operador in ('nao', '!'):
                return not op
        except:
            pass
        
        return None


def typeof(valor: Any) -> str:
    """Determina o tipo de um valor Python"""
    if isinstance(valor, bool):
        return 'booleano'
    elif isinstance(valor, int):
        return 'inteiro'
    elif isinstance(valor, float):
        return 'decimal'
    elif isinstance(valor, str):
        return 'texto'
    elif isinstance(valor, (list, tuple)):
        return 'lista'
    elif isinstance(valor, dict):
        return 'dicionario'
    else:
        return 'vazio'


def optimize(ast: Programa) -> Programa:
    """Função de conveniência para otimização"""
    optimizer = Optimizer()
    return optimizer.optimize(ast)


if __name__ == '__main__':
    from compiler.lexer import tokenize
    from compiler.parser import parse
    from compiler.semantic import analyze
    
    code = """
    variavel x = 5 + 3
    variavel y = x * 1
    inteiro z = 10 * 0
    """
    
    tokens = tokenize(code)
    ast = parse(tokens)
    ast = analyze(ast)
    
    optimizer = Optimizer()
    ast = optimizer.optimize(ast)
    
    print(f"Otimizações aplicadas: {optimizer.optimizacoes_aplicadas}")
    print(f"Total: {optimizer.estatisticas.total()}")
