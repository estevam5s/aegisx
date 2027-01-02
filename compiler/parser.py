"""
AegisX Parser - Análise Sintática
Constrói a Árvore Sintática Abstrata (AST) a partir dos tokens
"""

from typing import List, Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum

from compiler.lexer import Token, TokenType, Lexer


# ============================================================================
# Nodes da AST - Representam elementos syntaxicos
# ============================================================================

@dataclass
class ASTNode:
    """Classe base para todos os nós da AST"""
    linha: int = 0
    coluna: int = 0
    
    def __repr__(self):
        return f"{self.__class__.__name__}()"


@dataclass
class Programa(ASTNode):
    """Programa completo - nó raiz"""
    declaracoes: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Programa({len(self.declaracoes)} declaracoes)"


@dataclass
class Literal(ASTNode):
    """Literal (número, texto, booleano)"""
    valor: Any = None
    tipo: str = ""
    
    def __repr__(self):
        return f"Literal({self.tipo}: {self.valor})"


@dataclass
class Identificador(ASTNode):
    """Referência a um identificador"""
    nome: str = ""
    
    def __repr__(self):
        return f"Identificador({self.nome})"


@dataclass
class Tipo(ASTNode):
    """Tipo de dado"""
    nome: str = ""
    parametros: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Tipo({self.nome})"


@dataclass
class Atribuicao(ASTNode):
    """Atribuição de valor a variável"""
    alvo: ASTNode = None
    valor: ASTNode = None
    
    def __repr__(self):
        return f"Atribuicao({self.alvo} = {self.valor})"


@dataclass
class DeclaracaoVariavel(ASTNode):
    """Declaração de variável"""
    nome: str = ""
    tipo: Optional[ASTNode] = None
    valor: Optional[ASTNode] = None
    mutavel: bool = True
    constante: bool = False
    
    def __repr__(self):
        return f"DeclaracaoVariavel({self.nome}: {self.tipo})"


@dataclass
class DeclaracaoFuncao(ASTNode):
    """Declaração de função"""
    nome: str = ""
    parametros: List['Parametro'] = field(default_factory=list)
    retorno: Optional[ASTNode] = None
    corpo: List[ASTNode] = field(default_factory=list)
    decoradores: List[ASTNode] = field(default_factory=list)
    assincrono: bool = False
    
    def __repr__(self):
        return f"DeclaracaoFuncao({self.nome})"


@dataclass
class Parametro(ASTNode):
    """Parâmetro de função"""
    nome: str = ""
    tipo: Optional[ASTNode] = None
    valor_default: Optional[ASTNode] = None
    
    def __repr__(self):
        return f"Parametro({self.nome}: {self.tipo})"


@dataclass
class ChamadaFuncao(ASTNode):
    """Chamada de função"""
    nome: ASTNode = None
    argumentos: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"ChamadaFuncao({self.nome})"


@dataclass
class ExpressaoBinaria(ASTNode):
    """Expressão binária (a op b)"""
    esquerda: ASTNode = None
    operador: str = ""
    direita: ASTNode = None
    
    def __repr__(self):
        return f"ExpressaoBinaria({self.esquerda} {self.operador} {self.direita})"


@dataclass
class ExpressaoUnaria(ASTNode):
    """Expressão unária (op expr)"""
    operador: str = ""
    operando: ASTNode = None
    
    def __repr__(self):
        return f"ExpressaoUnaria({self.operador}{self.operando})"


@dataclass
class Se(ASTNode):
    """Estrutura se-senao"""
    condicao: ASTNode = None
    entao: List[ASTNode] = field(default_factory=list)
    senaose: List[tuple] = field(default_factory=list)  # [(condicao, corpo)]
    senao: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Se(condicao={self.condicao})"


@dataclass
class Escolha(ASTNode):
    """Estrutura escolha-caso"""
    expressao: ASTNode = None
    casos: List['Caso'] = field(default_factory=list)
    padrao: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Escolha({self.expressao})"


@dataclass
class Caso(ASTNode):
    """Caso em estrutura escolha"""
    valores: List[ASTNode] = field(default_factory=list)
    corpo: List[ASTNode] = field(default_factory=list)


@dataclass
class Para(ASTNode):
    """Estrutura para (for)"""
    inicializacao: ASTNode = None
    condicao: ASTNode = None
    atualizacao: ASTNode = None
    corpo: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Para({self.inicializacao}; {self.condicao}; {self.atualizacao})"


@dataclass
class Enquanto(ASTNode):
    """Estrutura enquanto (while)"""
    condicao: ASTNode = None
    corpo: List[ASTNode] = field(default_factory=list)
    faca: bool = False
    
    def __repr__(self):
        return f"Enquanto({self.condicao})"


@dataclass
class ParaCada(ASTNode):
    """Estrutura paraCada (foreach)"""
    variavel: str = ""
    iteravel: ASTNode = None
    corpo: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"ParaCada({self.variavel} in {self.iteravel})"


@dataclass
class Retornar(ASTNode):
    """Comando retornar"""
    valor: Optional[ASTNode] = None
    
    def __repr__(self):
        return f"Retornar({self.valor})"


@dataclass
class Quebrar(ASTNode):
    """Comando quebrar"""
    def __repr__(self):
        return f"Quebrar()"


@dataclass
class Continuar(ASTNode):
    """Comando continuar"""
    def __repr__(self):
        return f"Continuar()"


@dataclass
class Classe(ASTNode):
    """Declaração de classe"""
    nome: str = ""
    herda: Optional[ASTNode] = None
    interfaces: List[ASTNode] = field(default_factory=list)
    corpo: List[ASTNode] = field(default_factory=list)
    abstrata: bool = False
    
    def __repr__(self):
        return f"Classe({self.nome})"


@dataclass
class Interface(ASTNode):
    """Declaração de interface"""
    nome: str = ""
    metodos: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"Interface({self.nome})"


@dataclass
class Propriedade(ASTNode):
    """Propriedade de classe"""
    nome: str = ""
    tipo: Optional[ASTNode] = None
    valor: Optional[ASTNode] = None
    visibilidade: str = "publico"
    estatica: bool = False
    
    def __repr__(self):
        return f"Propriedade({self.nome}: {self.tipo})"


@dataclass
class Metodo(ASTNode):
    """Método de classe"""
    nome: str = ""
    parametros: List[Parametro] = field(default_factory=list)
    retorno: Optional[ASTNode] = None
    corpo: List[ASTNode] = field(default_factory=list)
    visibilidade: str = "publico"
    abstrato: bool = False
    virtual: bool = False
    sobrescrito: bool = False
    estatico: bool = False
    construtor: bool = False
    
    def __repr__(self):
        return f"Metodo({self.nome})"


@dataclass
class Tentarpassar(ASTNode):
    """Bloco tentar-capturar"""
    tentar: List[ASTNode] = field(default_factory=list)
    capturar: List['Capturar'] = field(default_factory=list)
    finalmente: List[ASTNode] = field(default_factory=list)


@dataclass
class Capturar(ASTNode):
    """Bloco capturar (exception handler)"""
    tipo: Optional[str] = None
    variavel: Optional[str] = None
    corpo: List[ASTNode] = field(default_factory=list)


@dataclass
class Lancar(ASTNode):
    """Comando lançar exceção"""
    expressao: ASTNode = None
    
    def __repr__(self):
        return f"Lancar({self.expressao})"


@dataclass
class Indexador(ASTNode):
    """Acesso a elemento (array[index])"""
    objeto: ASTNode = None
    indice: ASTNode = None
    
    def __repr__(self):
        return f"Indexador({self.objeto}[{self.indice}])"


@dataclass
class AcessoMembro(ASTNode):
    """Acesso a membro de objeto (obj.membro)"""
    objeto: ASTNode = None
    membro: str = ""
    
    def __repr__(self):
        return f"AcessoMembro({self.objeto}.{self.membro})"


@dataclass
class ListaLiteral(ASTNode):
    """Literal de lista [a, b, c]"""
    elementos: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"ListaLiteral({len(self.elementos)} elementos)"


@dataclass
class DicionarioLiteral(ASTNode):
    """Literal de dicionario {a: b, c: d}"""
    entradas: List[tuple] = field(default_factory=list)
    
    def __repr__(self):
        return f"DicionarioLiteral({len(self.entradas)} entradas)"


@dataclass
class TuplaLiteral(ASTNode):
    """Literal de tupla (a, b, c)"""
    elementos: List[ASTNode] = field(default_factory=list)
    
    def __repr__(self):
        return f"TuplaLiteral({len(self.elementos)} elementos)"


@dataclass
class Importar(ASTNode):
    """Declaração importar"""
    modulo: str = ""
    alias: Optional[str] = None
    itens: List[str] = field(default_factory=list)
    
    def __repr__(self):
        return f"Importar({self.modulo})"


@dataclass
class NovaLinha(ASTNode):
    """Indicador de nova linha (para controle de escopo)"""
    def __repr__(self):
        return f"NovaLinha()"


# ============================================================================
# Parser
# ============================================================================

class ParserError(Exception):
    def __init__(self, mensagem, token: Token):
        self.mensagem = mensagem
        self.token = token
        super().__init__(f"Erro sintático na linha {token.linha}: {mensagem}")


class Parser:
    """
    Parser para AegisX
    Constrói a AST a partir dos tokens
    """
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.posicao = 0
        self.erros: List[str] = []
        
    def parse(self) -> Programa:
        """Parseia o código fonte e retorna a AST"""
        declaracoes = []
        
        while not self._is_fim():
            try:
                decl = self._declaracao()
                if decl:
                    declaracoes.append(decl)
            except ParserError as e:
                self.erros.append(str(e))
                self._sincronizar()
                
        return Programa(declaracoes=declaracoes)
    
    def _is_fim(self) -> bool:
        return self._atual().tipo == TokenType.FIM_DE_ARQUIVO
    
    def _atual(self) -> Token:
        if self.posicao >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[self.posicao]
    
    def _proximo(self, offset: int = 1) -> Token:
        pos = self.posicao + offset
        if pos >= len(self.tokens):
            return self.tokens[-1]
        return self.tokens[pos]
    
    def _avancar(self) -> Token:
        token = self._atual()
        if not self._is_fim():
            self.posicao += 1
        return token
    
    def _verificar(self, *tipos) -> bool:
        return self._atual().tipo in tipos
    
    def _combinar(self, *tipos) -> bool:
        if self._is_fim():
            return False
        return self._atual().tipo in tipos
    
    def _esperar(self, tipo, mensagem=None):
        if not self._verificar(tipo):
            token = self._atual()
            msg = mensagem or f"Esperado {tipo}, encontrado {token.tipo}"
            raise ParserError(msg, token)
        return self._avancar()
    
    def _declaracao(self) -> Optional[ASTNode]:
        """Declaração principal"""
        token = self._atual()
        
        # Pular novas linhas
        while self._verificar(TokenType.NOVA_LINHA):
            self._avancar()
            
        if self._is_fim():
            return None
            
        # Palavras-chave de declaração
        if self._verificar(TokenType.VARIAVEL, TokenType.IMUTAVEL, TokenType.CONSTANTE):
            return self._declaracao_variavel()
        
        if self._verificar(TokenType.FUNCAO):
            return self._declaracao_funcao()
        
        if self._verificar(TokenType.CLASSE):
            return self._declaracao_classe()
        
        if self._verificar(TokenType.INTERFACE):
            return self._declaracao_interface()
        
        if self._verificar(TokenType.ESTRUTURA):
            return self._declaracao_estrutura()
        
        if self._verificar(TokenType.ENUM):
            return self._declaracao_enum()
        
        if self._verificar(TokenType.IMPORTAR):
            return self._importar()
        
        if self._verificar(TokenType.SE):
            return self._se()
        
        if self._verificar(TokenType.ENQUANTO):
            return self._enquanto()
        
        if self._verificar(TokenType.PARA):
            return self._para()
        
        if self._verificar(TokenType.PARACADA):
            return self._para_cada()
        
        if self._verificar(TokenType.ESCOLHA):
            return self._escolha()
        
        if self._verificar(TokenType.TENTAR):
            return self._tentar()
        
        if self._verificar(TokenType.QUEBRAR):
            return self._quebrar()
        
        if self._verificar(TokenType.CONTINUAR):
            return self._continuar()
        
        if self._verificar(TokenType.RETORNAR):
            return self._retornar()
        
        if self._verificar(TokenType.LANCAR):
            return self._lancar()
        
        # Expressão como declaração
        return self._expressao()
    
    def _declaracao_variavel(self) -> DeclaracaoVariavel:
        """Declaração de variável: variavel x = 10"""
        token = self._avancar()
        
        mutavel = token.tipo == TokenType.VARIAVEL
        constante = token.tipo == TokenType.CONSTANTE
        
        # Nome da variável
        nome = self._avancar().valor
        
        # Tipo opcional
        tipo = None
        if self._verificar(TokenType.DOIS_PONTOS):
            self._avancar()
            tipo = self._tipo()
        
        # Valor inicial
        valor = None
        if self._verificar(TokenType.ATRIBUIR):
            self._avancar()
            valor = self._expressao()
        
        return DeclaracaoVariavel(
            nome=nome,
            tipo=tipo,
            valor=valor,
            mutavel=mutavel,
            constante=constante,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _declaracao_funcao(self) -> DeclaracaoFuncao:
        """Declaração de função"""
        token = self._avancar()
        
        assincrono = False
        if self._verificar(TokenType.ASSINCRONO):
            assincrono = True
            self._avancar()
        
        nome = self._avancar().valor
        
        self._esperar(TokenType.PARENTESES_ABRE)
        
        # Parâmetros
        parametros = []
        while not self._verificar(TokenType.PARENTESES_FECHA):
            if parametros:
                self._esperar(TokenType.VIRGULA)
            
            param = self._parametro()
            parametros.append(param)
        
        self._esperar(TokenType.PARENTESES_FECHA)
        
        # Tipo de retorno
        retorno = None
        if self._verificar(TokenType.SETA):
            self._avancar()
            retorno = self._tipo()
        
        # Corpo da função
        self._esperar(TokenType.CHAVE_ABRE)
        corpo = self._bloco()
        
        return DeclaracaoFuncao(
            nome=nome,
            parametros=parametros,
            retorno=retorno,
            corpo=corpo,
            assincrono=assincrono,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _parametro(self) -> Parametro:
        """Parâmetro de função"""
        nome = self._avancar().valor
        
        tipo = None
        if self._verificar(TokenType.DOIS_PONTOS):
            self._avancar()
            tipo = self._tipo()
        
        valor_default = None
        if self._verificar(TokenType.ATRIBUIR):
            self._avancar()
            valor_default = self._expressao()
        
        return Parametro(nome=nome, tipo=tipo, valor_default=valor_default)
    
    def _declaracao_classe(self) -> Classe:
        """Declaração de classe"""
        token = self._avancar()
        
        nome = self._avancar().valor
        
        # Herança
        herda = None
        if self._verificar(TokenType.HERDA):
            self._avancar()
            herda = self._tipo()
        
        # Interfaces
        interfaces = []
        # Simplificado por agora
        
        # Corpo da classe
        self._esperar(TokenType.CHAVE_ABRE)
        corpo = self._bloco()
        
        return Classe(
            nome=nome,
            herda=herda,
            interfaces=interfaces,
            corpo=corpo,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _declaracao_interface(self) -> Interface:
        """Declaração de interface"""
        token = self._avancar()
        nome = self._avancar().valor
        
        self._esperar(TokenType.CHAVE_ABRE)
        # Simplificado - corpo seria parseado aqui
        self._esperar(TokenType.CHAVE_FECHA)
        
        return Interface(nome=nome, linha=token.linha, coluna=token.coluna)
    
    def _declaracao_estrutura(self) -> Classe:
        """Declaração de estrutura (struct)"""
        return self._declaracao_classe()  # Similar a classe por agora
    
    def _declaracao_enum(self) -> ASTNode:
        """Declaração de enum"""
        token = self._avancar()
        nome = self._avancar().valor
        
        valores = []
        self._esperar(TokenType.CHAVE_ABRE)
        
        while not self._verificar(TokenType.CHAVE_FECHA):
            valores.append(self._avancar().valor)
            if self._verificar(TokenType.VIRGULA):
                self._avancar()
        
        self._esperar(TokenType.CHAVE_FECHA)
        
        return ASTNode()  # Simplificado
    
    def _importar(self) -> Importar:
        """Declaração importar"""
        token = self._avancar()
        caminho = self._avancar().valor
        
        alias = None
        if self._verificar(TokenType.IDENTIFICADOR):
            alias = self._avancar().valor
        
        return Importar(modulo=caminho, alias=alias)
    
    def _bloco(self) -> List[ASTNode]:
        """Parseia um bloco de código"""
        declaracoes = []
        
        while not self._verificar(TokenType.CHAVE_FECHA) and not self._is_fim():
            decl = self._declaracao()
            if decl:
                declaracoes.append(decl)
        
        if self._verificar(TokenType.CHAVE_FECHA):
            self._avancar()
        
        return declaracoes
    
    def _se(self) -> Se:
        """Estrutura se-senao"""
        token = self._avancar()
        
        self._esperar(TokenType.PARENTESES_ABRE)
        condicao = self._expressao()
        self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.CHAVE_ABRE)
        entao = self._bloco()
        
        senaose = []
        senao = []
        
        while self._verificar(TokenType.SENAOSE):
            self._avancar()
            self._esperar(TokenType.PARENTESES_ABRE)
            cond = self._expressao()
            self._esperar(TokenType.PARENTESES_FECHA)
            self._esperar(TokenType.CHAVE_ABRE)
            corpo = self._bloco()
            senaose.append((cond, corpo))
        
        if self._verificar(TokenType.SENAO):
            self._avancar()
            self._esperar(TokenType.CHAVE_ABRE)
            senao = self._bloco()
        
        return Se(
            condicao=condicao,
            entao=entao,
            senaose=senaose,
            senao=senao,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _enquanto(self) -> Enquanto:
        """Estrutura enquanto"""
        token = self._avancar()
        
        self._esperar(TokenType.PARENTESES_ABRE)
        condicao = self._expressao()
        self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.CHAVE_ABRE)
        corpo = self._bloco()
        
        return Enquanto(
            condicao=condicao,
            corpo=corpo,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _para(self) -> Para:
        """Estrutura para (for)"""
        token = self._avancar()
        
        self._esperar(TokenType.PARENTESES_ABRE)
        
        inicializacao = None
        if not self._verificar(TokenType.PONTO_VIRGULA):
            inicializacao = self._declaracao()
        self._esperar(TokenType.PONTO_VIRGULA)
        
        condicao = None
        if not self._verificar(TokenType.PONTO_VIRGULA):
            condicao = self._expressao()
        self._esperar(TokenType.PONTO_VIRGULA)
        
        atualizacao = None
        if not self._verificar(TokenType.PARENTESES_FECHA):
            atualizacao = self._expressao()
        self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.CHAVE_ABRE)
        corpo = self._bloco()
        
        return Para(
            inicializacao=inicializacao,
            condicao=condicao,
            atualizacao=atualizacao,
            corpo=corpo,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _para_cada(self) -> ParaCada:
        """Estrutura paraCada (foreach)"""
        token = self._avancar()
        
        self._esperar(TokenType.PARENTESES_ABRE)
        variavel = self._avancar().valor
        
        # "em" ou "in" keyword
        self._avancar()  # Skip 'em'
        
        iteravel = self._expressao()
        self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.CHAVE_ABRE)
        corpo = self._bloco()
        
        return ParaCada(
            variavel=variavel,
            iteravel=iteravel,
            corpo=corpo,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _escolha(self) -> Escolha:
        """Estrutura escolha-caso"""
        token = self._avancar()
        
        self._esperar(TokenType.PARENTESES_ABRE)
        expressao = self._expressao()
        self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.CHAVE_ABRE)
        
        casos = []
        padrao = []
        
        while self._verificar(TokenType.CASO):
            valores = []
            self._avancar()
            
            while not self._verificar(TokenType.DOIS_PONTOS):
                if valores:
                    self._esperar(TokenType.VIRGULA)
                valores.append(self._expressao())
            
            self._esperar(TokenType.DOIS_PONTOS)
            corpo = self._bloco_sem_chave()
            
            casos.append(Caso(valores=valores, corpo=corpo))
        
        if self._verificar(TokenType.PADRAO):
            self._avancar()
            self._esperar(TokenType.DOIS_PONTOS)
            padrao = self._bloco_sem_chave()
        
        self._esperar(TokenType.CHAVE_FECHA)
        
        return Escolha(
            expressao=expressao,
            casos=casos,
            padrao=padrao,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _bloco_sem_chave(self) -> List[ASTNode]:
        """Bloco sem chaves (para caso em escolha)"""
        declaracoes = []
        
        while not self._verificar(TokenType.CASO, TokenType.PADRAO, TokenType.CHAVE_FECHA) and not self._is_fim():
            decl = self._declaracao()
            if decl:
                declaracoes.append(decl)
        
        return declaracoes
    
    def _tentar(self) -> Tentarpassar:
        """Bloco tentar-capturar"""
        token = self._avancar()
        
        self._esperar(TokenType.CHAVE_ABRE)
        tentar = self._bloco()
        
        capturar = []
        if self._verificar(TokenType.CAPTURAR):
            self._avancar()
            self._esperar(TokenType.PARENTESES_ABRE)
            
            tipo_excecao = None
            variavel = None
            
            if self._verificar(TokenType.IDENTIFICADOR):
                tipo_excecao = self._avancar().valor
                
                if self._verificar(TokenType.IDENTIFICADOR):
                    variavel = self._avancar().valor
            
            self._esperar(TokenType.PARENTESES_FECHA)
            self._esperar(TokenType.CHAVE_ABRE)
            corpo_captura = self._bloco()
            
            capturar.append(Capturar(tipo=tipo_excecao, variavel=variavel, corpo=corpo_captura))
        
        finalmente = []
        if self._verificar(TokenType.FINALMENTE):
            self._avancar()
            self._esperar(TokenType.CHAVE_ABRE)
            finalmente = self._bloco()
        
        return Tentarpassar(
            tentar=tentar,
            capturar=capturar,
            finalmente=finalmente,
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _quebrar(self) -> Quebrar:
        token = self._avancar()
        return Quebrar(linha=token.linha, coluna=token.coluna)
    
    def _continuar(self) -> Continuar:
        token = self._avancar()
        return Continuar(linha=token.linha, coluna=token.coluna)
    
    def _retornar(self) -> Retornar:
        token = self._avancar()
        valor = None
        if not self._verificar(TokenType.NOVA_LINHA, TokenType.CHAVE_FECHA):
            valor = self._expressao()
        return Retornar(valor=valor, linha=token.linha, coluna=token.coluna)
    
    def _lancar(self) -> Lancar:
        token = self._avancar()
        expressao = self._expressao()
        return Lancar(expressao=expressao, linha=token.linha, coluna=token.coluna)
    
    def _tipo(self) -> Tipo:
        """Parseia um tipo"""
        nome = self._avancar().valor
        
        parametros = []
        if self._verificar(TokenType.MENOR):
            self._avancar()
            while True:
                parametros.append(self._tipo())
                if not self._verificar(TokenType.VIRGULA):
                    break
                self._avancar()
            self._esperar(TokenType.MAIOR)
        
        return Tipo(nome=nome, parametros=parametros)
    
    # =========================================================================
    # Expressões
    # =========================================================================
    
    def _expressao(self) -> ASTNode:
        return self._ou()
    
    def _ou(self) -> ASTNode:
        """Operador ou"""
        esquerda = self._e()
        
        while self._verificar(TokenType.OU):
            operador = self._avancar().valor
            direita = self._e()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _e(self) -> ASTNode:
        """Operador e"""
        esquerda = self._igualdade()
        
        while self._verificar(TokenType.E):
            operador = self._avancar().valor
            direita = self._igualdade()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _igualdade(self) -> ASTNode:
        """Operadores de igualdade == !="""
        esquerda = self._comparacao()
        
        while self._verificar(TokenType.IGUAL, TokenType.DIFERENTE):
            operador = self._avancar().valor
            direita = self._comparacao()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _comparacao(self) -> ASTNode:
        """Operadores de comparação > < >= <="""
        esquerda = self._adicao()
        
        while self._verificar(TokenType.MAIOR, TokenType.MENOR, TokenType.MAIORIGUAL, TokenType.MENORIGUAL):
            operador = self._avancar().valor
            direita = self._adicao()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _adicao(self) -> ASTNode:
        """Operadores + -"""
        esquerda = self._multiplicacao()
        
        while self._verificar(TokenType.MAIS, TokenType.MENOS):
            operador = self._avancar().valor
            direita = self._multiplicacao()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _multiplicacao(self) -> ASTNode:
        """Operadores * / %"""
        esquerda = self._unaria()
        
        while self._verificar(TokenType.MULTIPLICAR, TokenType.DIVIDIR, TokenType.MODULO):
            operador = self._avancar().valor
            direita = self._unaria()
            esquerda = ExpressaoBinaria(esquerda=esquerda, operador=operador, direita=direita)
        
        return esquerda
    
    def _unaria(self) -> ASTNode:
        """Operadores unários - ! nao"""
        if self._verificar(TokenType.NAO, TokenType.EXCLAMACAO):
            operador = self._avancar().valor
            operando = self._unaria()
            return ExpressaoUnaria(operador=operador, operando=operando)
        
        if self._verificar(TokenType.MENOS):
            operador = self._avancar().valor
            operando = self._unaria()
            return ExpressaoUnaria(operador=operador, operando=operando)
        
        return self._posfixo()
    
    def _posfixo(self) -> ASTNode:
        """Expressões de acesso pós-fixo"""
        primaria = self._primaria()
        
        while True:
            if self._verificar(TokenType.PONTO):
                self._avancar()
                membro = self._avancar().valor
                primaria = AcessoMembro(objeto=primaria, membro=membro)
            
            elif self._verificar(TokenType.COLCHETE_ABRE):
                self._avancar()
                indice = self._expressao()
                self._esperar(TokenType.COLCHETE_FECHA)
                primaria = Indexador(objeto=primaria, indice=indice)
            
            elif self._verificar(TokenType.PARENTESES_ABRE):
                argumentos = []
                self._avancar()
                
                while not self._verificar(TokenType.PARENTESES_FECHA):
                    if argumentos:
                        self._esperar(TokenType.VIRGULA)
                    argumentos.append(self._expressao())
                
                self._esperar(TokenType.PARENTESES_FECHA)
                primaria = ChamadaFuncao(nome=primaria, argumentos=argumentos)
            
            else:
                break
        
        return primaria
    
    def _primaria(self) -> ASTNode:
        """Expressões primárias (literais, identificadores, etc)"""
        token = self._atual()
        
        # Literais
        if self._verificar(TokenType.INTEIRO_LITERAL):
            self._avancar()
            return Literal(valor=token.valor, tipo='inteiro', linha=token.linha, coluna=token.coluna)
        
        if self._verificar(TokenType.DECIMAL_LITERAL):
            self._avancar()
            return Literal(valor=token.valor, tipo='decimal', linha=token.linha, coluna=token.coluna)
        
        if self._verificar(TokenType.TEXTO_LITERAL):
            self._avancar()
            return Literal(valor=token.valor, tipo='texto', linha=token.linha, coluna=token.coluna)
        
        if self._verificar(TokenType.BOOLEANO_LITERAL):
            self._avancar()
            return Literal(valor=token.valor, tipo='booleano', linha=token.linha, coluna=token.coluna)
        
        # Identificador
        if self._verificar(TokenType.IDENTIFICADOR):
            self._avancar()
            return Identificador(nome=token.valor, linha=token.linha, coluna=token.coluna)
        
        # Lista literal
        if self._verificar(TokenType.COLCHETE_ABRE):
            return self._lista_literal()
        
        # Tupla literal
        if self._verificar(TokenType.PARENTESES_ABRE):
            return self._tupla_literal()
        
        # Parênteses para груповар
        if self._verificar(TokenType.PARENTESES_ABRE):
            self._avancar()
            expr = self._expressao()
            self._esperar(TokenType.PARENTESES_FECHA)
            return expr
        
        # Lambda
        if self._verificar(TokenType.LAMBDA):
            return self._lambda()
        
        # Função anônima
        if self._verificar(TokenType.FUNCAO):
            return self._declaracao_funcao()
        
        raise ParserError(f"Expressão esperada, encontrado {token.tipo}", token)
    
    def _lista_literal(self) -> ListaLiteral:
        """Literal de lista [a, b, c]"""
        token = self._avancar()
        elementos = []
        
        while not self._verificar(TokenType.COLCHETE_FECHA):
            if elementos:
                self._esperar(TokenType.VIRGULA)
            elementos.append(self._expressao())
        
        self._esperar(TokenType.COLCHETE_FECHA)
        
        return ListaLiteral(elementos=elementos, linha=token.linha, coluna=token.coluna)
    
    def _tupla_literal(self) -> TuplaLiteral:
        """Literal de tupla (a, b, c)"""
        token = self._avancar()
        elementos = []
        
        while not self._verificar(TokenType.PARENTESES_FECHA):
            if elementos:
                self._esperar(TokenType.VIRGULA)
            elementos.append(self._expressao())
        
        self._esperar(TokenType.PARENTESES_FECHA)
        
        return TuplaLiteral(elementos=elementos, linha=token.linha, coluna=token.coluna)
    
    def _lambda(self) -> DeclaracaoFuncao:
        """Expressão lambda"""
        token = self._avancar()
        
        parametros = []
        
        if self._verificar(TokenType.PARENTESES_ABRE):
            self._avancar()
            while not self._verificar(TokenType.PARENTESES_FECHA):
                if parametros:
                    self._esperar(TokenType.VIRGULA)
                parametros.append(self._parametro())
            self._esperar(TokenType.PARENTESES_FECHA)
        
        self._esperar(TokenType.SETA)
        
        corpo = self._expressao()
        
        return DeclaracaoFuncao(
            nome="<lambda>",
            parametros=parametros,
            corpo=[Retornar(valor=corpo)],
            linha=token.linha,
            coluna=token.coluna
        )
    
    def _sincronizar(self):
        """Sincroniza o parser após erro"""
        self._avancar()
        
        while not self._is_fim():
            if self._verificar(TokenType.CHAVE_FECHA):
                self._avancar()
                return
            
            if self._verificar(TokenType.VARIAVEL, TokenType.FUNCAO, TokenType.CLASSE):
                return
            
            self._avancar()


def parse(tokens: List[Token]) -> Programa:
    """Função de conveniência para parsear"""
    parser = Parser(tokens)
    return parser.parse()


if __name__ == '__main__':
    from compiler.lexer import tokenize
    
    code = """
    variavel x = 10
    texto nome = "AegisX"
    
    funcao somar(a: inteiro, b: inteiro) -> inteiro {
        retornar a + b
    }
    
    se x > 5 {
        logar("Maior que 5")
    }
    """
    
    tokens = tokenize(code)
    parser = Parser(tokens)
    ast = parser.parse()
    print(ast)
