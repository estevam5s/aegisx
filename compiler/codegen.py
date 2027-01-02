"""
AegisX Code Generator - Gerador de Bytecode
Gera bytecode para a Máquina Virtual AegisX
"""

from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
import struct
import json

from compiler.parser import (
    Programa, ASTNode, Literal, Identificador, ExpressaoBinaria,
    ExpressaoUnaria, DeclaracaoVariavel, DeclaracaoFuncao,
    Se, Para, Enquanto, ParaCada, Escolha, Caso, Retornar, Quebrar,
    Continuar, ChamadaFuncao, Classe, Interface, Tentarpassar,
    Lancar, Indexador, AcessoMembro, Tipo, Parametro, Propriedade,
    Metodo, Importar, Capturar, ListaLiteral, TuplaLiteral, DicionarioLiteral
)


# ============================================================================
# Códigos de Operação (Opcodes)
# ============================================================================

class Opcode:
    """Códigos de operação para a VM AegisX"""
    
    # Instruções de pilha
    LOAD_CONST = 0x01      # Carrega constante
    LOAD_VAR = 0x02        # Carrega variável
    STORE_VAR = 0x03       # Armazena variável
    LOAD_GLOBAL = 0x04      # Carrega global
    STORE_GLOBAL = 0x05     # Armazena global
    
    # Operações aritméticas
    ADD = 0x10              # +
    SUB = 0x11              # -
    MUL = 0x12              # *
    DIV = 0x13              # /
    MOD = 0x14              # %
    NEG = 0x15              # Negativo unário
    
    # Operações lógicas
    AND = 0x20              # e
    OR = 0x21               # ou
    NOT = 0x22              # nao
    
    # Comparações
    EQ = 0x30               # ==
    NE = 0x31               # !=
    GT = 0x32               # >
    LT = 0x33               # <
    GE = 0x34               # >=
    LE = 0x35               # <=
    
    # Controle de fluxo
    JUMP = 0x40             # Jump incondicional
    JUMP_IF_FALSE = 0x41    # Jump se falso
    JUMP_IF_TRUE = 0x42     # Jump se verdadeiro
    CALL = 0x43             # Chamar função
    RETURN = 0x44           # Retornar
    CALL_BUILTIN = 0x45     # Chamar função built-in
    
    # Estruturas de dados
    BUILD_LIST = 0x50       # Criar lista
    BUILD_TUPLE = 0x51      # Criar tupla
    BUILD_DICT = 0x52       # Criar dicionário
    GET_INDEX = 0x53        # Obter elemento por índice
    SET_INDEX = 0x54        # Definir elemento por índice
    GET_ATTR = 0x55         # Obter atributo
    SET_ATTR = 0x56         # Definir atributo
    
    # Loop
    FOR_ITER = 0x60         # Iterador para loop
    FOR_LOOP = 0x61         # Para loop
    BREAK = 0x62            # Quebrar loop
    CONTINUE = 0x63         # Continuar loop
    
    # Exceções
    RAISE = 0x70            # Lancar exceção
    TRY_START = 0x71        # Início de try
    TRY_END = 0x72          # Fim de try
    EXCEPT = 0x73           # Capturar exceção
    
    # Segurança
    CHECK_PERMISSION = 0x80 # Verificar permissão
    AUDIT = 0x81            # Registrar auditoria
    
    # Misc
    NOP = 0x00              # Sem operação
    POP = 0xFF              # Pop da pilha
    DUP = 0xFE              # Duplicar topo
    SWAP = 0xFD             # Trocar topo


# Mapeamento de operações para opcodes
OPCODE_MAP = {
    '+': Opcode.ADD,
    '-': Opcode.SUB,
    '*': Opcode.MUL,
    '/': Opcode.DIV,
    '%': Opcode.MOD,
    '==': Opcode.EQ,
    '!=': Opcode.NE,
    '>': Opcode.GT,
    '<': Opcode.LT,
    '>=': Opcode.GE,
    '<=': Opcode.LE,
    'e': Opcode.AND,
    'ou': Opcode.OR,
    'nao': Opcode.NOT,
}


# ============================================================================
# Gerador de Bytecode
# ============================================================================

@dataclass
class FuncaoInfo:
    """Informações sobre uma função compilada"""
    nome: str
    param_names: List[str]
    n_params: int
    n_locals: int
    bytecode: bytearray
    constantes: List[Any]
    labels: Dict[str, int] = field(default_factory=dict)
    escopo: str = "global"


@dataclass
class BreakTarget:
    """Alvo para jump de break"""
    endereco: int = 0
    offset: int = 0


class CodeGenerator:
    """
    Gerador de Bytecode para AegisX
    Converte AST em bytecode para a VM
    """
    
    def __init__(self):
        self.bytecode = bytearray()
        self.constantes: List[Any] = []
        self.nomes_variaveis: List[str] = []
        self.funcoes: Dict[str, FuncaoInfo] = {}
        self.funcao_atual: Optional[FuncaoInfo] = None
        self.escopo_variaveis: List[Dict[str, int]] = [{}]
        self.break_stack: List[BreakTarget] = []
        self.continue_stack: List[BreakTarget] = []
        self.label_counter = 0
        
    def generate(self, ast: Programa) -> bytearray:
        """Gera bytecode a partir da AST"""
        
        # Reset state
        self.bytecode = bytearray()
        self.constantes = []
        self.nomes_variaveis = []
        self.funcoes = {}
        
        # Compilar cada declaração
        for decl in ast.declaracoes:
            self._compilar_declaracao(decl)
        
        # Adicionar instrução de parada
        self._emit(Opcode.NOP)
        
        return bytes(self.bytecode)
    
    def _emit(self, opcode: int, *args):
        """Emite uma instrução de bytecode"""
        self.bytecode.append(opcode)
        
        for arg in args:
            if isinstance(arg, int):
                # Empacotar inteiro (4 bytes)
                self.bytecode.extend(struct.pack('>i', arg))
            elif isinstance(arg, float):
                self.bytecode.extend(struct.pack('>d', arg))
            elif isinstance(arg, str):
                # String: primeiro o comprimento, depois os bytes
                arg_bytes = arg.encode('utf-8')
                self.bytecode.extend(struct.pack('>i', len(arg_bytes)))
                self.bytecode.extend(arg_bytes)
            elif isinstance(arg, bytes):
                self.bytecode.extend(arg)
    
    def _emit_label(self, nome: str):
        """Registra um label"""
        if self.funcao_atual:
            self.funcao_atual.labels[nome] = len(self.funcao_atual.bytecode)
    
    def _add_constante(self, valor: Any) -> int:
        """Adiciona uma constante e retorna seu índice"""
        # Para objetos complexos, serializar
        if isinstance(valor, bytes):
            valor = valor.hex()
        elif isinstance(valor, (dict, list)):
            valor = json.dumps(valor)
        
        # Verificar se já existe
        for i, c in enumerate(self.constantes):
            if c == valor:
                return i
        
        # Adicionar nova
        self.constantes.append(valor)
        return len(self.constantes) - 1
    
    def _add_variavel(self, nome: str) -> int:
        """Adiciona uma variável e retorna seu índice"""
        if nome not in self.nomes_variaveis:
            self.nomes_variaveis.append(nome)
        return self.nomes_variaveis.index(nome)
    
    def _get_variavel(self, nome: str) -> Optional[int]:
        """Obtém índice de variável"""
        return self.nomes_variaveis.index(nome) if nome in self.nomes_variaveis else None
    
    def _compilar_declaracao(self, decl: ASTNode):
        """Compila uma declaração"""
        
        if isinstance(decl, DeclaracaoVariavel):
            return self._compilar_declaracao_variavel(decl)
        
        if isinstance(decl, DeclaracaoFuncao):
            return self._compilar_declaracao_funcao(decl)
        
        if isinstance(decl, Se):
            return self._compilar_se(decl)
        
        if isinstance(decl, Para):
            return self._compilar_para(decl)
        
        if isinstance(decl, Enquanto):
            return self._compilar_enquanto(decl)
        
        if isinstance(decl, ParaCada):
            return self._compilar_para_cada(decl)
        
        if isinstance(decl, Escolha):
            return self._compilar_escolha(decl)
        
        if isinstance(decl, Retornar):
            return self._compilar_retornar(decl)
        
        if isinstance(decl, Quebrar):
            return self._compilar_quebrar(decl)
        
        if isinstance(decl, Continuar):
            return self._compilar_continuar(decl)
        
        if isinstance(decl, Tentarpassar):
            return self._compilar_tentar(decl)
        
        if isinstance(decl, Lancar):
            return self._compilar_lancar(decl)
        
        if isinstance(decl, Importar):
            return self._compilar_importar(decl)
        
        # Expressão como declaração
        if decl is not None:
            self._compilar_expressao(decl)
            self._emit(Opcode.POP)  # Descartar valor
    
    def _compilar_declaracao_variavel(self, decl: DeclaracaoVariavel):
        """Compila declaração de variável"""
        
        # Compilar valor
        if decl.valor:
            self._compilar_expressao(decl.valor)
        else:
            # Variável sem inicialização - carregar nulo
            idx = self._add_constante(None)
            self._emit(Opcode.LOAD_CONST, idx)
        
        # Armazenar variável
        idx = self._add_variavel(decl.nome)
        
        if decl.constante:
            # Constante - não pode ser modificada depois
            self._emit(Opcode.STORE_VAR, idx)
        else:
            self._emit(Opcode.STORE_VAR, idx)
    
    def _compilar_declaracao_funcao(self, decl: DeclaracaoFuncao):
        """Compila declaração de função"""
        
        # Criar info da função
        funcao_info = FuncaoInfo(
            nome=decl.nome,
            param_names=[p.nome for p in decl.parametros],
            n_params=len(decl.parametros),
            n_locals=0,
            bytecode=bytearray(),
            constantes=[]
        )
        
        # Salvar função atual e criar nova
        funcao_anterior = self.funcao_atual
        self.funcao_atual = funcao_info
        
        # Adicionar parâmetros como variáveis locais
        for i, param in enumerate(decl.parametros):
            self._add_variavel(param.nome)
        
        # Compilar corpo
        for stmt in decl.corpo:
            self._compilar_declaracao(stmt)
        
        # Se não tem retorno explícito, retornar None
        if not decl.corpo or not isinstance(decl.corpo[-1], Retornar):
            self._emit(Opcode.LOAD_CONST, self._add_constante(None))
            self._emit(Opcode.RETURN)
        
        # Restaurar função anterior
        self.funcao_atual = funcao_anterior
        
        # Adicionar função ao globals
        idx = self._add_variavel(decl.nome)
        # Carregar bytecode da função como constante (convertido para hex)
        func_idx = self._add_constante({
            'nome': decl.nome,
            'parametros': [p.nome for p in decl.parametros],
            'bytecode': bytes(funcao_info.bytecode).hex(),
            'constantes': funcao_info.constantes
        })
        self._emit(Opcode.LOAD_CONST, func_idx)
        self._emit(Opcode.STORE_VAR, idx)
    
    def _compilar_se(self, node: Se):
        """Compila estrutura se-senao"""
        
        # Compilar condição
        self._compilar_expressao(node.condicao)
        
        # Jump para else se falso
        else_label = f"_else_{self.label_counter}"
        self.label_counter += 1
        self._emit(Opcode.JUMP_IF_FALSE, 0)  # Placeholder
        jump_pos = len(self.bytecode) - 4
        
        # Compilar bloco then
        for stmt in node.entao:
            self._compilar_declaracao(stmt)
        
        # Jump para após else
        end_label = f"_end_{self.label_counter}"
        self.label_counter += 1
        self._emit(Opcode.JUMP, 0)
        end_jump_pos = len(self.bytecode) - 4
        
        # Patch else jump
        self._patch_jump(jump_pos)
        
        # Compilar else
        if node.senao or node.senaose:
            for stmt in node.senao:
                self._compilar_declaracao(stmt)
        
        # Patch end jump
        self._patch_jump(end_jump_pos)
    
    def _compilar_para(self, node: Para):
        """Compila estrutura para (for)"""
        
        # Inicialização
        if node.inicializacao:
            self._compilar_declaracao(node.inicializacao)
        
        loop_start = len(self.bytecode)
        
        # Condição
        if node.condicao:
            self._compilar_expressao(node.condicao)
            self._emit(Opcode.JUMP_IF_FALSE, 0)
            cond_jump_pos = len(self.bytecode) - 4
        
        # Corpo
        self.break_stack.append(BreakTarget())
        for stmt in node.corpo:
            self._compilar_declaracao(stmt)
        self.break_stack.pop()
        
        # Atualização
        if node.atualizacao:
            self._compilar_expressao(node.atualizacao)
            self._emit(Opcode.POP)
        
        # Jump back
        self._emit(Opcode.JUMP, loop_start)
        
        # Patch condition jump
        if node.condicao:
            self._patch_jump(cond_jump_pos)
    
    def _compilar_enquanto(self, node: Enquanto):
        """Compila estrutura enquanto (while)"""
        
        loop_start = len(self.bytecode)
        
        # Condição
        self._compilar_expressao(node.condicao)
        self._emit(Opcode.JUMP_IF_FALSE, 0)
        cond_jump_pos = len(self.bytecode) - 4
        
        # Corpo
        self.break_stack.append(BreakTarget())
        self.continue_stack.append(BreakTarget())
        for stmt in node.corpo:
            self._compilar_declaracao(stmt)
        self.break_stack.pop()
        self.continue_stack.pop()
        
        # Jump back
        self._emit(Opcode.JUMP, loop_start)
        
        # Patch condition jump
        self._patch_jump(cond_jump_pos)
    
    def _compilar_para_cada(self, node: ParaCada):
        """Compila estrutura paraCada (foreach)"""
        
        # Compilar iterável
        self._compilar_expressao(node.iteravel)
        
        # Obter iterador
        self._emit(Opcode.FOR_ITER)
        iter_idx = len(self.bytecode)
        
        # Extrair elemento
        idx = self._add_variavel(node.variavel)
        self._emit(Opcode.STORE_VAR, idx)
        
        # Corpo
        for stmt in node.corpo:
            self._compilar_declaracao(stmt)
        
        # Jump back
        self._emit(Opcode.JUMP, iter_idx)
        
        # Patch for end
        self._emit(Opcode.POP)
    
    def _compilar_escolha(self, node: Escolha):
        """Compila estrutura escolha-caso"""
        
        # Compilar expressão
        self._compilar_expressao(node.expressao)
        
        # Por agora, implementação simples com if-else chains
        # (otimização futura: jump table)
        for i, caso in enumerate(node.casos):
            for valor in caso.valores:
                self._compilar_expressao(node.expressao)
                self._compilar_expressao(valor)
                self._emit(Opcode.EQ)
                self._emit(Opcode.JUMP_IF_FALSE, 0)
                jump_pos = len(self.bytecode) - 4
            
            for stmt in caso.corpo:
                self._compilar_declaracao(stmt)
            
            self._patch_jump(jump_pos)
        
        # Padrão (default)
        for stmt in node.padrao:
            self._compilar_declaracao(stmt)
    
    def _compilar_retornar(self, node: Retornar):
        """Compila comando retornar"""
        
        if node.valor:
            self._compilar_expressao(node.valor)
        else:
            self._emit(Opcode.LOAD_CONST, self._add_constante(None))
        
        self._emit(Opcode.RETURN)
    
    def _compilar_quebrar(self, node: Quebrar):
        """Compila comando quebrar"""
        
        self._emit(Opcode.BREAK)
    
    def _compilar_continuar(self, node: Continuar):
        """Compila comando continuar"""
        
        self._emit(Opcode.CONTINUE)
    
    def _compilar_tentar(self, node: Tentarpassar):
        """Compila estrutura tentar-capturar"""
        
        # TRY_START
        self._emit(Opcode.TRY_START)
        
        # Compilar bloco try
        for stmt in node.tentar:
            self._compilar_declaracao(stmt)
        
        # TRY_END
        self._emit(Opcode.TRY_END)
        
        # Compilar except
        for capturar in node.capturar:
            self._emit(Opcode.EXCEPT)
            if capturar.variavel:
                idx = self._add_variavel(capturar.variavel)
                self._emit(Opcode.STORE_VAR, idx)
            
            for stmt in capturar.corpo:
                self._compilar_declaracao(stmt)
        
        # Finally
        if node.finalmente:
            for stmt in node.finalmente:
                self._compilar_declaracao(stmt)
    
    def _compilar_lancar(self, node: Lancar):
        """Compila comando lançar"""
        
        self._compilar_expressao(node.expressao)
        self._emit(Opcode.RAISE)
    
    def _compilar_importar(self, node: Importar):
        """Compila declaração importar"""
        
        # Adicionar path como constante
        idx = self._add_constante(node.modulo)
        self._emit(Opcode.LOAD_CONST, idx)
        self._emit(Opcode.CALL_BUILTIN, self._add_variavel('importar'))
    
    def _compilar_expressao(self, expr: ASTNode):
        """Compila uma expressão"""
        
        if expr is None:
            return
        
        if isinstance(expr, Literal):
            return self._compilar_literal(expr)
        
        if isinstance(expr, Identificador):
            return self._compilar_identificador(expr)
        
        if isinstance(expr, ExpressaoBinaria):
            return self._compilar_expressao_binaria(expr)
        
        if isinstance(expr, ExpressaoUnaria):
            return self._compilar_expressao_unaria(expr)
        
        if isinstance(expr, ChamadaFuncao):
            return self._compilar_chamada_funcao(expr)
        
        if isinstance(expr, Indexador):
            return self._compilar_indexador(expr)
        
        if isinstance(expr, AcessoMembro):
            return self._compilar_acesso_membro(expr)
        
        if isinstance(expr, ListaLiteral):
            return self._compilar_lista_literal(expr)
    
    def _compilar_literal(self, lit: Literal):
        """Compila literal"""
        
        idx = self._add_constante(lit.valor)
        self._emit(Opcode.LOAD_CONST, idx)
    
    def _compilar_identificador(self, ident: Identificador):
        """Compila identificador"""
        
        idx = self._get_variavel(ident.nome)
        
        if idx is not None:
            self._emit(Opcode.LOAD_VAR, idx)
        else:
            # Tentar função built-in
            self._emit(Opcode.LOAD_GLOBAL, self._add_variavel(ident.nome))
    
    def _compilar_expressao_binaria(self, expr: ExpressaoBinaria):
        """Compila expressão binária"""
        
        # Compilar operandos
        self._compilar_expressao(expr.esquerda)
        self._compilar_expressao(expr.direita)
        
        # Emitir operação
        op = OPCODE_MAP.get(expr.operador)
        
        if op:
            self._emit(op)
        else:
            raise ValueError(f"Operador desconhecido: {expr.operador}")
    
    def _compilar_expressao_unaria(self, expr: ExpressaoUnaria):
        """Compila expressão unária"""
        
        self._compilar_expressao(expr.operando)
        
        if expr.operador == '-':
            self._emit(Opcode.NEG)
        elif expr.operador in ('nao', '!'):
            self._emit(Opcode.NOT)
    
    def _compilar_chamada_funcao(self, call: ChamadaFuncao):
        """Compila chamada de função"""
        
        # Compilar argumentos
        for arg in call.argumentos:
            self._compilar_expressao(arg)
        
        # Compilar função
        if isinstance(call.nome, Identificador):
            nome = call.nome.nome
            
            # Verificar se é função built-in
            funcoes_builtin = ['imprimir', 'logar', 'tamanho', 'tipo', 'inteiro', 
                              'decimal', 'texto', 'booleano', 'lista', 'dicionario',
                              'entrada', 'aleatorio', 'ordenar', 'reverter', 'abs',
                              'arredondar', 'maximo', 'minimo', 'soma', 'media']
            
            if nome in funcoes_builtin:
                self._emit(Opcode.CALL_BUILTIN, self._add_variavel(nome), len(call.argumentos))
            else:
                # Carregar função
                idx = self._get_variavel(nome)
                if idx is not None:
                    self._emit(Opcode.LOAD_VAR, idx)
                else:
                    self._emit(Opcode.LOAD_GLOBAL, self._add_variavel(nome))
                
                self._emit(Opcode.CALL, len(call.argumentos))
        else:
            # Expressão como função
            self._compilar_expressao(call.nome)
            self._emit(Opcode.CALL, len(call.argumentos))
    
    def _compilar_indexador(self, expr: Indexador):
        """Compila indexação (array[index])"""
        
        self._compilar_expressao(expr.objeto)
        self._compilar_expressao(expr.indice)
        self._emit(Opcode.GET_INDEX)
    
    def _compilar_acesso_membro(self, expr: AcessoMembro):
        """Compila acesso a membro (obj.membro)"""
        
        self._compilar_expressao(expr.objeto)
        idx = self._add_constante(expr.membro)
        self._emit(Opcode.GET_ATTR)
    
    def _compilar_lista_literal(self, expr: ListaLiteral):
        """Compila literal de lista"""
        
        for elem in expr.elementos:
            self._compilar_expressao(elem)
        
        self._emit(Opcode.BUILD_LIST, len(expr.elementos))
    
    def _patch_jump(self, pos: int):
        """Corrige posição de jump"""
        
        current = len(self.bytecode)
        offset = current - pos - 4
        
        # Atualizar o valor na posição
        self.bytecode[pos:pos+4] = struct.pack('>i', offset)


def generate(ast: Programa) -> bytes:
    """Função de conveniência para geração de bytecode"""
    generator = CodeGenerator()
    return generator.generate(ast)


if __name__ == '__main__':
    from compiler.lexer import tokenize
    from compiler.parser import parse
    from compiler.semantic import analyze
    from compiler.optimizer import optimize
    
    code = """
    variavel x = 10
    variavel y = 20
    inteiro z = x + y
    """
    
    tokens = tokenize(code)
    ast = parse(tokens)
    ast = analyze(ast)
    ast = optimize(ast)
    
    bytecode = generate(ast)
    print(f"Bytecode gerado: {len(bytecode)} bytes")
    print(f"Bytes: {bytecode.hex()}")
