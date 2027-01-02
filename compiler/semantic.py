"""
AegisX Semantic Analyzer - Análise Semântica
Verifica tipos, escopos, símbolos e outras regras semânticas
"""

from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, field
from collections import defaultdict
import copy

from compiler.parser import (
    Programa, ASTNode, DeclaracaoVariavel, DeclaracaoFuncao, 
    Se, Para, Enquanto, ParaCada, Escolha, Classe, Interface,
    Tentarpassar, Retornar, Quebrar, Continuar, ChamadaFuncao,
    Identificador, Literal, ExpressaoBinaria, ExpressaoUnaria,
    Indexador, AcessoMembro, Tipo, Parametro, Propriedade, Metodo,
    Importar, Capturar, Lancar
)


class SemanticError(Exception):
    def __init__(self, mensagem, node: ASTNode = None):
        self.mensagem = mensagem
        self.node = node
        linha = node.linha if node else 0
        super().__init__(f"Erro semântico na linha {linha}: {mensagem}")


@dataclass
class Simbolo:
    """Representa um símbolo na tabela de símbolos"""
    nome: str
    tipo: Any
    escopo: str
    mutavel: bool = True
    constante: bool = False
    visivel: bool = True
    definicao: Optional[ASTNode] = None


@dataclass
class InfoFuncao:
    """Informações sobre uma função"""
    nome: str
    parametros: List[Parametro]
    retorno: Optional[Tipo]
    corpo: List[ASTNode]
    aridade: int = 0
    assincrona: bool = False


@dataclass  
class InfoClasse:
    """Informações sobre uma classe"""
    nome: str
    herda: Optional[str]
    interfaces: List[str]
    propriedades: Dict[str, Propriedade]
    metodos: Dict[str, Metodo]
    abstrata: bool = False


class Escopo:
    """Gerencia escopo léxico"""
    
    def __init__(self, nome: str = "global", pai: 'Escopo' = None):
        self.nome = nome
        self.pai = pai
        self.simbolos: Dict[str, Simbolo] = {}
        self.funcoes: Dict[str, InfoFuncao] = {}
        self.classes: Dict[str, InfoClasse] = {}
        self.tipos: Dict[str, Tipo] = {}
        
    def definir(self, simbolo: Simbolo):
        self.simbolos[simbolo.nome] = simbolo
        
    def buscar(self, nome: str) -> Optional[Simbolo]:
        if nome in self.simbolos:
            return self.simbolos[nome]
        if self.pai:
            return self.pai.buscar(nome)
        return None
    
    def buscar_local(self, nome: str) -> Optional[Simbolo]:
        return self.simbolos.get(nome)
    
    def definir_funcao(self, info: InfoFuncao):
        self.funcoes[info.nome] = info
        
    def buscar_funcao(self, nome: str) -> Optional[InfoFuncao]:
        if nome in self.funcoes:
            return self.funcoes[nome]
        if self.pai:
            return self.pai.buscar_funcao(nome)
        return None
    
    def definir_classe(self, info: InfoClasse):
        self.classes[info.nome] = info
        
    def buscar_classe(self, nome: str) -> Optional[InfoClasse]:
        if nome in self.classes:
            return self.classes[nome]
        if self.pai:
            return self.pai.buscar_classe(nome)
        return None
    
    def definir_tipo(self, tipo: Tipo):
        self.tipos[tipo.nome] = tipo
        
    def buscar_tipo(self, nome: str) -> Optional[Tipo]:
        if nome in self.tipos:
            return self.tipos[nome]
        if self.pai:
            return self.pai.buscar_tipo(nome)
        return None
    
    def criar_filho(self, nome: str) -> 'Escopo':
        return Escopo(nome, self)


class SemanticAnalyzer:
    """
    Analisador Semântico para AegisX
    Realiza verificação de tipos, escopo e outras análises
    """
    
    # Mapeamento de operadores para tipos resultantes
    OPERADORES_ARITMETICOS = {'+', '-', '*', '/', '%'}
    OPERADORES_COMPARACAO = {'==', '!=', '>', '<', '>=', '<='}
    OPERADORES_LOGICOS = {'e', 'ou', 'nao'}
    
    # Tipos primitivos
    TIPOS_PRIMITIVOS = {
        'inteiro', 'decimal', 'booleano', 'caractere', 
        'texto', 'bytes', 'vazio', 'lista', 'tupla', 
        'dicionario', 'conjunto'
    }
    
    def __init__(self):
        self.escopo_global = Escopo("global")
        self.escopo_atual = self.escopo_global
        self.erros: List[str] = []
        self.avancos: List[str] = []
        self.funcao_atual: Optional[InfoFuncao] = None
        self.classe_atual: Optional[InfoClasse] = None
        self.loop_depth = 0
        
        self._inicializar_biblioteca_padrao()
    
    def _inicializar_biblioteca_padrao(self):
        """Inicializa símbolos built-in"""
        
        # Funções built-in
        funcoes_builtin = [
            ('imprimir', 'vazio', [('valor', 'texto')]),
            ('logar', 'vazio', [('mensagem', 'texto')]),
            ('tamanho', 'inteiro', [('valor', 'texto')]),
            ('tipo', 'texto', [('valor', 'vazio')]),
            ('inteiro', 'inteiro', [('valor', 'texto')]),
            ('decimal', 'decimal', [('valor', 'texto')]),
            ('texto', 'texto', [('valor', 'vazio')]),
            ('booleano', 'booleano', [('valor', 'vazio')]),
            ('lista', 'lista', [('valor', 'vazio')]),
            ('dicionario', 'dicionario', [('valor', 'vazio')]),
            ('entrada', 'texto', []),
            ('aleatorio', 'inteiro', [('min', 'inteiro'), ('max', 'inteiro')]),
            ('ordenar', 'lista', [('lista', 'lista')]),
            ('reverter', 'lista', [('lista', 'lista')]),
            ('abs', 'decimal', [('valor', 'decimal')]),
            ('arredondar', 'inteiro', [('valor', 'decimal')]),
            ('maximo', 'vazio', [('valores', 'lista')]),
            ('minimo', 'vazio', [('valores', 'lista')]),
            ('soma', 'decimal', [('valores', 'lista')]),
            ('media', 'decimal', [('valores', 'lista')]),
        ]
        
        for nome, retorno, params in funcoes_builtin:
            param_list = [Parametro(nome=p[0], tipo=Tipo(nome=p[1])) for p in params]
            info = InfoFuncao(
                nome=nome,
                parametros=param_list,
                retorno=Tipo(nome=retorno),
                corpo=[],
                aridade=len(params)
            )
            self.escopo_global.definir_funcao(info)
        
        # Tipos built-in
        for tipo in self.TIPOS_PRIMITIVOS:
            self.escopo_global.definir_tipo(Tipo(nome=tipo))
    
    def analyze(self, ast: Programa) -> Programa:
        """Executa análise semântica na AST"""
        
        # Declarar todas as funções e classes primeiro (forward declaration)
        self._declaracoes_preliminares(ast.declaracoes)
        
        # Analisar cada declaração
        declaracoes_analisadas = []
        for decl in ast.declaracoes:
            try:
                analised = self._analisar_declaracao(decl)
                declaracoes_analisadas.append(analised)
            except SemanticError as e:
                self.erros.append(str(e))
        
        ast.declaracoes = declaracoes_analisadas
        
        if self.erros:
            for erro in self.erros:
                print(f"ERRO: {erro}")
            raise SemanticError(f"{len(self.erros)} erro(s) semântico(s) encontrado(s)")
        
        return ast
    
    def _declaracoes_preliminares(self, declaracoes: List[ASTNode]):
        """Faz forward declaration de funções e classes"""
        
        for decl in declaracoes:
            if isinstance(decl, DeclaracaoFuncao):
                self._declarar_funcao_preliminar(decl)
            elif isinstance(decl, Classe):
                self._declarar_classe_preliminar(decl)
            elif isinstance(decl, DeclaracaoVariavel):
                # Não precisa de forward declaration
                pass
    
    def _declarar_funcao_preliminar(self, decl: DeclaracaoFuncao):
        """Declara função sem analisar corpo (forward declaration)"""
        
        info = InfoFuncao(
            nome=decl.nome,
            parametros=decl.parametros,
            retorno=decl.retorno,
            corpo=decl.corpo,
            aridade=len(decl.parametros),
            assincrona=decl.assincrono
        )
        
        self.escopo_atual.definir_funcao(info)
    
    def _declarar_classe_preliminar(self, decl: Classe):
        """Declara classe sem analisar corpo (forward declaration)"""
        
        herda_nome = decl.herda.nome if decl.herda else None
        interfaces_nomes = [i.nome for i in decl.interfaces]
        
        info = InfoClasse(
            nome=decl.nome,
            herda=herda_nome,
            interfaces=interfaces_nomes,
            propriedades={},
            metodos={},
            abstrata=decl.abstrata
        )
        
        self.escopo_atual.definir_classe(info)
    
    def _analisar_declaracao(self, decl: ASTNode) -> ASTNode:
        """Analisa uma declaração"""
        
        if isinstance(decl, DeclaracaoVariavel):
            return self._analisar_declaracao_variavel(decl)
        
        if isinstance(decl, DeclaracaoFuncao):
            return self._analisar_declaracao_funcao(decl)
        
        if isinstance(decl, Classe):
            return self._analisar_declaracao_classe(decl)
        
        if isinstance(decl, Se):
            return self._analisar_se(decl)
        
        if isinstance(decl, Para):
            return self._analisar_para(decl)
        
        if isinstance(decl, Enquanto):
            return self._analisar_enquanto(decl)
        
        if isinstance(decl, ParaCada):
            return self._analisar_para_cada(decl)
        
        if isinstance(decl, Escolha):
            return self._analisar_escolha(decl)
        
        if isinstance(decl, Tentarpassar):
            return self._analisar_tentar(decl)
        
        if isinstance(decl, Retornar):
            return self._analisar_retornar(decl)
        
        if isinstance(decl, Quebrar):
            return self._analisar_quebrar(decl)
        
        if isinstance(decl, Continuar):
            return self._analisar_continuar(decl)
        
        if isinstance(decl, Importar):
            return self._analisar_importar(decl)
        
        if isinstance(decl, Lancar):
            return self._analisar_lancar(decl)
        
        # Expressão como declaração
        if decl is not None:
            return self._analisar_expressao(decl)
        
        return decl
    
    def _analisar_declaracao_variavel(self, decl: DeclaracaoVariavel) -> DeclaracaoVariavel:
        """Analisa declaração de variável"""
        
        # Verificar se já existe no escopo
        simbolo_existente = self.escopo_atual.buscar_local(decl.nome)
        if simbolo_existente:
            raise SemanticError(f"Variável '{decl.nome}' já declarada neste escopo", decl)
        
        # Analisar tipo se especificado
        tipo_info = None
        if decl.tipo:
            tipo_info = self._analisar_tipo(decl.tipo)
        
        # Analisar valor inicial
        tipo_valor = None
        if decl.valor:
            decl.valor = self._analisar_expressao(decl.valor)
            tipo_valor = self._inferir_tipo(decl.valor)
        
        # Verificar compatibilidade de tipos
        if tipo_info and tipo_valor:
            if not self._tipos_compativeis(tipo_info, tipo_valor):
                raise SemanticError(
                    f"Tipos incompatíveis: esperado '{tipo_info.nome}', encontrado '{tipo_valor.nome}'",
                    decl
                )
        
        # Inferir tipo se não especificado
        if not tipo_info and tipo_valor:
            tipo_info = tipo_valor
        
        # Criar símbolo
        simbolo = Simbolo(
            nome=decl.nome,
            tipo=tipo_info,
            escopo=self.escopo_atual.nome,
            mutavel=decl.mutavel,
            constante=decl.constante,
            definicao=decl
        )
        
        self.escopo_atual.definir(simbolo)
        
        return decl
    
    def _analisar_declaracao_funcao(self, decl: DeclaracaoFuncao) -> DeclaracaoFuncao:
        """Analisa declaração de função"""
        
        funcao_anterior = self.funcao_atual
        self.funcao_atual = InfoFuncao(
            nome=decl.nome,
            parametros=decl.parametros,
            retorno=decl.retorno,
            corpo=decl.corpo,
            aridade=len(decl.parametros),
            assincrona=decl.assincrono
        )
        
        # Criar escopo local
        escopo_funcao = self.escopo_atual.criar_filho(decl.nome)
        
        # Declarar parâmetros
        for param in decl.parametros:
            tipo_param = self._analisar_tipo(param.tipo) if param.tipo else None
            
            simbolo = Simbolo(
                nome=param.nome,
                tipo=tipo_param,
                escopo=escopo_funcao.nome,
                mutavel=False,
                definicao=param
            )
            escopo_funcao.definir(simbolo)
        
        self.escopo_atual = escopo_funcao
        
        # Analisar corpo
        decl.corpo = self._analisar_bloco(decl.corpo)
        
        # Verificar retorno
        self._verificar_retorno_funcao(decl)
        
        self.escopo_atual = self.escopo_atual.pai
        self.funcao_atual = funcao_anterior
        
        return decl
    
    def _analisar_declaracao_classe(self, decl: Classe) -> Classe:
        """Analisa declaração de classe"""
        
        # Verificar herança
        if decl.herda:
            classe_pai = self.escopo_atual.buscar_classe(decl.herda.nome)
            if not classe_pai:
                raise SemanticError(f"Classe pai '{decl.herda.nome}' não encontrada", decl)
        
        # Criar escopo para classe
        escopo_classe = self.escopo_atual.criar_filho(decl.nome)
        
        classe_anterior = self.classe_atual
        self.classe_atual = InfoClasse(
            nome=decl.nome,
            herda=decl.herda.nome if decl.herda else None,
            interfaces=[],
            propriedades={},
            metodos={},
            abstrata=decl.abstrata
        )
        
        self.escopo_atual = escopo_classe
        
        # Analisar corpo (propriedades e métodos)
        for item in decl.corpo:
            if isinstance(item, Propriedade):
                item = self._analisar_propriedade(item)
                self.classe_atual.propriedades[item.nome] = item
            elif isinstance(item, Metodo):
                item = self._analisar_metodo(item)
                self.classe_atual.metodos[item.nome] = item
        
        decl.corpo = self._analisar_bloco(decl.corpo)
        
        self.escopo_atual = self.escopo_atual.pai
        self.classe_atual = classe_anterior
        
        # Atualizar info da classe
        self.escopo_atual.definir_classe(self.classe_atual)
        
        return decl
    
    def _analisar_propriedade(self, prop: Propriedade) -> Propriedade:
        """Analisa propriedade de classe"""
        
        if prop.tipo:
            prop.tipo = self._analisar_tipo(prop.tipo)
        
        if prop.valor:
            prop.valor = self._analisar_expressao(prop.valor)
        
        return prop
    
    def _analisar_metodo(self, metodo: Metodo) -> Metodo:
        """Analisa método de classe"""
        
        if metodo.tipo:
            metodo.retorno = self._analisar_tipo(metodo.tipo)
        
        # Criar escopo para método
        escopo_metodo = self.escopo_atual.criar_filho(metodo.nome)
        
        # Declarar parâmetros
        for param in metodo.parametros:
            tipo_param = self._analisar_tipo(param.tipo) if param.tipo else None
            simbolo = Simbolo(
                nome=param.nome,
                tipo=tipo_param,
                escopo=escopo_metodo.nome,
                mutavel=False
            )
            escopo_metodo.definir(simbolo)
        
        self.escopo_atual = escopo_metodo
        
        # Analisar corpo
        metodo.corpo = self._analisar_bloco(metodo.corpo)
        
        self.escopo_atual = self.escopo_atual.pai
        
        return metodo
    
    def _analisar_bloco(self, declaracoes: List[ASTNode]) -> List[ASTNode]:
        """Analisa um bloco de código"""
        
        resultado = []
        for decl in declaracoes:
            analised = self._analisar_declaracao(decl)
            resultado.append(analised)
        
        return resultado
    
    def _analisar_se(self, node: Se) -> Se:
        """Analisa estrutura se-senao"""
        
        node.condicao = self._analisar_expressao(node.condicao)
        
        tipo_cond = self._inferir_tipo(node.condicao)
        if tipo_cond.nome != 'booleano':
            raise SemanticError("Condição de 'se' deve ser booleana", node.condicao)
        
        # Criar escopo para cada branch
        escopo_entrada = self.escopo_atual.criar_filho("se_então")
        self.escopo_atual = escopo_entrada
        node.entao = self._analisar_bloco(node.entao)
        self.escopo_atual = self.escopo_atual.pai
        
        for cond, corpo in node.senaose:
            cond = self._analisar_expressao(cond)
            escopo = self.escopo_atual.criar_filho("senaose")
            self.escopo_atual = escopo
            corpo = self._analisar_bloco(corpo)
            self.escopo_atual = self.escopo_atual.pai
        
        if node.senao:
            escopo = self.escopo_atual.criar_filho("senao")
            self.escopo_atual = escopo
            node.senao = self._analisar_bloco(node.senao)
            self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_para(self, node: Para) -> Para:
        """Analisa estrutura para (for)"""
        
        escopo = self.escopo_atual.criar_filho("para")
        self.escopo_atual = escopo
        self.loop_depth += 1
        
        if node.inicializacao:
            node.inicializacao = self._analisar_declaracao(node.inicializacao)
        
        if node.condicao:
            node.condicao = self._analisar_expressao(node.condicao)
        
        if node.atualizacao:
            node.atualizacao = self._analisar_expressao(node.atualizacao)
        
        node.corpo = self._analisar_bloco(node.corpo)
        
        self.loop_depth -= 1
        self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_enquanto(self, node: Enquanto) -> Enquanto:
        """Analisa estrutura enquanto (while)"""
        
        node.condicao = self._analisar_expressao(node.condicao)
        
        tipo_cond = self._inferir_tipo(node.condicao)
        if tipo_cond.nome != 'booleano':
            raise SemanticError("Condição de 'enquanto' deve ser booleana", node.condicao)
        
        escopo = self.escopo_atual.criar_filho("enquanto")
        self.escopo_atual = escopo
        self.loop_depth += 1
        
        node.corpo = self._analisar_bloco(node.corpo)
        
        self.loop_depth -= 1
        self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_para_cada(self, node: ParaCada) -> ParaCada:
        """Analisa estrutura paraCada (foreach)"""
        
        node.iteravel = self._analisar_expressao(node.iteravel)
        
        tipo_iteravel = self._inferir_tipo(node.iteravel)
        
        # Criar escopo com a variável de iteração
        escopo = self.escopo_atual.criar_filho("paraCada")
        self.escopo_atual = escopo
        self.loop_depth += 1
        
        # Inferir tipo do elemento
        tipo_elemento = tipo_iteravel
        if tipo_iteravel.nome == 'lista':
            if tipo_iteravel.parametros:
                tipo_elemento = tipo_iteravel.parametros[0]
            else:
                tipo_elemento = Tipo(nome='vazio')
        
        simbolo = Simbolo(
            nome=node.variavel,
            tipo=tipo_elemento,
            escopo=escopo.nome,
            mutavel=True
        )
        escopo.definir(simbolo)
        
        node.corpo = self._analisar_bloco(node.corpo)
        
        self.loop_depth -= 1
        self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_escolha(self, node: Escolha) -> Escolha:
        """Analisa estrutura escolha-caso"""
        
        node.expressao = self._analisar_expressao(node.expressao)
        
        for caso in node.casos:
            caso.valores = [self._analisar_expressao(v) for v in caso.valores]
            escopo = self.escopo_atual.criar_filho("caso")
            self.escopo_atual = escopo
            caso.corpo = self._analisar_bloco(caso.corpo)
            self.escopo_atual = self.escopo_atual.pai
        
        if node.padrao:
            escopo = self.escopo_atual.criar_filho("padrao")
            self.escopo_atual = escopo
            node.padrao = self._analisar_bloco(node.padrao)
            self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_tentar(self, node: Tentarpassar) -> Tentarpassar:
        """Analisa estrutura tentar-capturar"""
        
        escopo_tentar = self.escopo_atual.criar_filho("tentar")
        self.escopo_atual = escopo_tentar
        node.tentar = self._analisar_bloco(node.tentar)
        self.escopo_atual = self.escopo_atual.pai
        
        for capturar in node.capturar:
            escopo = self.escopo_atual.criar_filho("capturar")
            self.escopo_atual = escopo
            
            if capturar.variavel:
                simbolo = Simbolo(
                    nome=capturar.variavel,
                    tipo=Tipo(nome=capturar.tipo or 'excecao'),
                    escopo=escopo.nome,
                    mutavel=False
                )
                escopo.definir(simbolo)
            
            capturar.corpo = self._analisar_bloco(capturar.corpo)
            self.escopo_atual = self.escopo_atual.pai
        
        if node.finalmente:
            escopo = self.escopo_atual.criar_filho("finally")
            self.escopo_atual = escopo
            node.finalmente = self._analisar_bloco(node.finalmente)
            self.escopo_atual = self.escopo_atual.pai
        
        return node
    
    def _analisar_retornar(self, node: Retornar) -> Retornar:
        """Analisa comando retornar"""
        
        if not self.funcao_atual:
            raise SemanticError("'retornar' fora de função", node)
        
        if node.valor:
            node.valor = self._analisar_expressao(node.valor)
            
            # Verificar compatibilidade com tipo de retorno
            if self.funcao_atual.retorno:
                tipo_retorno = self._inferir_tipo(node.valor)
                if not self._tipos_compativeis(self.funcao_atual.retorno, tipo_retorno):
                    raise SemanticError(
                        f"Tipo de retorno incompatível: esperado '{self.funcao_atual.retorno.nome}', "
                        f"encontrado '{tipo_retorno.nome}'",
                        node
                    )
        
        return node
    
    def _verificar_retorno_funcao(self, decl: DeclaracaoFuncao):
        """Verifica se função tem retorno correto"""
        
        tipo_retorno = decl.retorno.nome if decl.retorno else 'vazio'
        
        # Verificar se existe caminho sem retorno
        tem_retorno = self._tem_retorno(decl.corpo)
        
        if tipo_retorno != 'vazio' and not tem_retorno:
            if decl.corpo:
                # Verificar último statement
                ultimo = decl.corpo[-1]
                if not isinstance(ultimo, Retornar):
                    pass  # Warning, não erro
        
        # Se retorna vazio, não pode ter valor
        if tipo_retorno == 'vazio' and tem_retorno:
            pass  # Poderia ser warning
    
    def _tem_retorno(self, corpo: List[ASTNode]) -> bool:
        """Verifica se bloco tem retorno"""
        
        for stmt in corpo:
            if isinstance(stmt, Retornar):
                return True
            if isinstance(stmt, Se):
                if stmt.entao and stmt.senao:
                    if self._tem_retorno(stmt.entao) and self._tem_retorno(stmt.senao):
                        return True
        
        return False
    
    def _analisar_quebrar(self, node: Quebrar) -> Quebrar:
        """Analisa comando quebrar"""
        
        if self.loop_depth == 0:
            raise SemanticError("'quebrar' fora de loop", node)
        
        return node
    
    def _analisar_continuar(self, node: Continuar) -> Continuar:
        """Analisa comando continuar"""
        
        if self.loop_depth == 0:
            raise SemanticError("'continuar' fora de loop", node)
        
        return node
    
    def _analisar_importar(self, node: Importar) -> Importar:
        """Analisa declaração importar"""
        # Por agora, apenas retorna o nó
        return node
    
    def _analisar_lancar(self, node: Lancar) -> Lancar:
        """Analisa comando lançar"""
        
        node.expressao = self._analisar_expressao(node.expressao)
        
        return node
    
    def _analisar_expressao(self, expr: ASTNode) -> ASTNode:
        """Analisa expressão"""
        
        if isinstance(expr, Literal):
            return expr
        
        if isinstance(expr, Identificador):
            return self._analisar_identificador(expr)
        
        if isinstance(expr, ChamadaFuncao):
            return self._analisar_chamada_funcao(expr)
        
        if isinstance(expr, ExpressaoBinaria):
            return self._analisar_expressao_binaria(expr)
        
        if isinstance(expr, ExpressaoUnaria):
            return self._analisar_expressao_unaria(expr)
        
        if isinstance(expr, Indexador):
            return self._analisar_indexador(expr)
        
        if isinstance(expr, AcessoMembro):
            return self._analisar_acesso_membro(expr)
        
        return expr
    
    def _analisar_identificador(self, ident: Identificador) -> Identificador:
        """Analisa identificador"""
        
        simbolo = self.escopo_atual.buscar(ident.nome)
        
        if not simbolo:
            # Verificar função built-in
            funcao = self.escopo_atual.buscar_funcao(ident.nome)
            if funcao:
                return ident
            
            raise SemanticError(f"Identificador '{ident.nome}' não encontrado", ident)
        
        return ident
    
    def _analisar_chamada_funcao(self, call: ChamadaFuncao) -> ChamadaFuncao:
        """Analisa chamada de função"""
        
        call.nome = self._analisar_expressao(call.nome)
        
        # Verificar argumentos
        for arg in call.argumentos:
            arg = self._analisar_expressao(arg)
        
        # Verificar função existe
        if isinstance(call.nome, Identificador):
            funcao = self.escopo_atual.buscar_funcao(call.nome.nome)
            
            if not funcao:
                raise SemanticError(f"Função '{call.nome.nome}' não encontrada", call)
            
            # Verificar aridade
            if len(call.argumentos) != funcao.aridade:
                raise SemanticError(
                    f"Número incorreto de argumentos para '{call.nome.nome}': "
                    f"esperado {funcao.aridade}, encontrado {len(call.argumentos)}",
                    call
                )
        
        return call
    
    def _analisar_expressao_binaria(self, expr: ExpressaoBinaria) -> ExpressaoBinaria:
        """Analisa expressão binária"""
        
        expr.esquerda = self._analisar_expressao(expr.esquerda)
        expr.direita = self._analisar_expressao(expr.direita)
        
        # Verificar tipos
        tipo_esq = self._inferir_tipo(expr.esquerda)
        tipo_dir = self._inferir_tipo(expr.direita)
        
        if expr.operador in self.OPERADORES_ARITMETICOS:
            if tipo_esq.nome not in ('inteiro', 'decimal') or tipo_dir.nome not in ('inteiro', 'decimal'):
                raise SemanticError(
                    f"Operador '{expr.operador}' requer tipos numéricos",
                    expr
                )
        
        if expr.operador in self.OPERADORES_COMPARACAO:
            if not self._tipos_compativeis(tipo_esq, tipo_dir):
                raise SemanticError(
                    f"Comparação entre tipos incompatíveis: '{tipo_esq.nome}' e '{tipo_dir.nome}'",
                    expr
                )
        
        if expr.operador in self.OPERADORES_LOGICOS:
            if tipo_esq.nome != 'booleano' or tipo_dir.nome != 'booleano':
                raise SemanticError(
                    f"Operador '{expr.operador}' requer operandos booleanos",
                    expr
                )
        
        return expr
    
    def _analisar_expressao_unaria(self, expr: ExpressaoUnaria) -> ExpressaoUnaria:
        """Analisa expressão unária"""
        
        expr.operando = self._analisar_expressao(expr.operando)
        
        tipo_op = self._inferir_tipo(expr.operando)
        
        if expr.operador == '-':
            if tipo_op.nome not in ('inteiro', 'decimal'):
                raise SemanticError(
                    f"Operador unário '-' requer tipo numérico",
                    expr
                )
        
        if expr.operador in ('nao', '!'):
            if tipo_op.nome != 'booleano':
                raise SemanticError(
                    f"Operador 'nao' requer tipo booleano",
                    expr
                )
        
        return expr
    
    def _analisar_indexador(self, expr: Indexador) -> Indexador:
        """Analisa acesso a elemento (array[index])"""
        
        expr.objeto = self._analisar_expressao(expr.objeto)
        expr.indice = self._analisar_expressao(expr.indice)
        
        tipo_obj = self._inferir_tipo(expr.objeto)
        
        if tipo_obj.nome not in ('lista', 'texto', 'dicionario'):
            raise SemanticError(
                f"Tipo '{tipo_obj.nome}' não suporta indexação",
                expr
            )
        
        return expr
    
    def _analisar_acesso_membro(self, expr: AcessoMembro) -> AcessoMembro:
        """Analisa acesso a membro (obj.membro)"""
        
        expr.objeto = self._analisar_expressao(expr.objeto)
        
        # Por agora, aceita qualquer membro
        return expr
    
    def _analisar_tipo(self, tipo: Tipo) -> Tipo:
        """Analisa e resolve tipo"""
        
        # Verificar se tipo existe
        tipo_encontrado = self.escopo_atual.buscar_tipo(tipo.nome)
        if not tipo_encontrado:
            # Verificar se é tipo genérico (Lista<T>, etc)
            if tipo.nome in self.TIPOS_PRIMITIVOS:
                return tipo
            raise SemanticError(f"Tipo '{tipo.nome}' não encontrado", tipo)
        
        return tipo_encontrado
    
    def _inferir_tipo(self, expr: ASTNode) -> Tipo:
        """Infere tipo de uma expressão"""
        
        if isinstance(expr, Literal):
            mapa_tipos = {
                'inteiro': 'inteiro',
                'decimal': 'decimal',
                'texto': 'texto',
                'booleano': 'booleano',
            }
            return Tipo(nome=mapa_tipos.get(expr.tipo, 'vazio'))
        
        if isinstance(expr, Identificador):
            simbolo = self.escopo_atual.buscar(expr.nome)
            if simbolo:
                return simbolo.tipo or Tipo(nome='vazio')
            return Tipo(nome='vazio')
        
        if isinstance(expr, ChamadaFuncao):
            if isinstance(expr.nome, Identificador):
                funcao = self.escopo_atual.buscar_funcao(expr.nome.nome)
                if funcao and funcao.retorno:
                    return funcao.retorno
            return Tipo(nome='vazio')
        
        if isinstance(expr, ExpressaoBinaria):
            op = expr.operador
            if op in ('+', '-', '*', '/', '%'):
                return Tipo(nome='decimal')
            if op in ('==', '!=', '>', '<', '>=', '<='):
                return Tipo(nome='booleano')
            if op in ('e', 'ou'):
                return Tipo(nome='booleano')
        
        if isinstance(expr, ExpressaoUnaria):
            if expr.operador in ('-', '+'):
                return Tipo(nome='decimal')
            if expr.operador in ('nao', '!'):
                return Tipo(nome='booleano')
        
        return Tipo(nome='vazio')
    
    def _tipos_compativeis(self, tipo1: Tipo, tipo2: Tipo) -> bool:
        """Verifica se dois tipos são compatíveis"""
        
        if tipo1.nome == tipo2.nome:
            return True
        
        # Inteiro é atribuível a decimal
        if tipo1.nome == 'decimal' and tipo2.nome == 'inteiro':
            return True
        
        # Qualquer coisa é atribuível a vazio
        if tipo1.nome == 'vazio':
            return True
        
        # Null/None兼容性
        if tipo1.nome == 'vazio' or tipo2.nome == 'vazio':
            return True
        
        return False


def analyze(ast: Programa) -> Programa:
    """Função de conveniência para análise semântica"""
    analyzer = SemanticAnalyzer()
    return analyzer.analyze(ast)


if __name__ == '__main__':
    from compiler.lexer import tokenize
    from compiler.parser import parse
    
    code = """
    variavel x = 10
    texto nome = "AegisX"
    
    funcao somar(a: inteiro, b: inteiro) -> inteiro {
        retornar a + b
    }
    """
    
    tokens = tokenize(code)
    ast = parse(tokens)
    ast = analyze(ast)
    print("Análise semântica concluída com sucesso!")
