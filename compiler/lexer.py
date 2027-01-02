"""
AegisX Lexer - Analisador Léxico
Tokeniza o código fonte em tokens significativos
"""

import re
from enum import Enum, auto
from dataclasses import dataclass
from typing import List, Optional, Tuple


class TokenType(Enum):
    # Controles de fluxo
    SE = 'se'
    SENAO = 'senao'
    SENAOSE = 'senaose'
    ESCOLHA = 'escolha'
    CASO = 'caso'
    PADRAO = 'padrao'
    PARA = 'para'
    ENQUANTO = 'enquanto'
    FACA = 'faca'
    PARACADA = 'paraCada'
    QUEBRAR = 'quebrar'
    CONTINUAR = 'continuar'
    RETORNAR = 'retornar'
    
    # Declarações
    VARIAVEL = 'variavel'
    IMUTAVEL = 'imutavel'
    CONSTANTE = 'constante'
    TIPO = 'tipo'
    ESTRUTURA = 'estrutura'
    ENUM = 'enum'
    ALIAS = 'alias'
    GLOBAL = 'global'
    LOCAL = 'local'
    
    # Tipos
    INTEIRO = 'inteiro'
    DECIMAL = 'decimal'
    BOOLEANO = 'booleano'
    CARACTERE = 'caractere'
    BYTES = 'bytes'
    TEXTO = 'texto'
    LISTA = 'lista'
    TUPLA = 'tupla'
    DICIONARIO = 'dicionario'
    CONJUNTO = 'conjunto'
    VAZIO = 'vazio'
    
    # Funções
    FUNCAO = 'funcao'
    LAMBDA = 'lambda'
    DECORADOR = 'decorador'
    ASSINCRONO = 'assincrono'
    AGUARDAR = 'aguardar'
    GERADOR = 'gerador'
    
    # OOP
    CLASSE = 'classe'
    OBJETO = 'objeto'
    CONSTRUTOR = 'construtor'
    HERDA = 'herda'
    INTERFACE = 'interface'
    ABSTRATA = 'abstrata'
    PUBLICO = 'publico'
    PRIVADO = 'privado'
    PROTEGIDO = 'protegido'
    ESTATICO = 'estatico'
    FINAL = 'final'
    VIRTUAL = 'virtual'
    SOBRESCREVER = 'sobrescrever'
    ISTO = 'isto'
    
    # Tratamento de erros
    TENTAR = 'tentar'
    CAPTURAR = 'capturar'
    FINALMENTE = 'finalmente'
    LANCAR = 'lancar'
    EXCECAO = 'excecao'
    EXCECAOSEGURANCA = 'excecaoSeguranca'
    EXCECAOPERMISSAO = 'excecaoPermissao'
    EXCECAOSANDBOX = 'excecaoSandbox'
    
    # Concorrência
    THREAD = 'thread'
    PROCESSO = 'processo'
    MUTEX = 'mutex'
    BLOQUEAR = 'bloquear'
    DESBLOQUEAR = 'desbloquear'
    EVENTO = 'evento'
    CANAL = 'canal'
    PARALELO = 'paralelo'
    
    # Memória
    ALOCAR = 'alocar'
    LIBERAR = 'liberar'
    HEAP = 'heap'
    PILHA = 'pilha'
    PONTECIROSEGURO = 'ponteiroSeguro'
    
    # Segurança
    PERMISSAO = 'permissao'
    AUDITAR = 'auditar'
    POLITICA = 'politica'
    SANDBOX = 'sandbox'
    ISOLADO = 'isolado'
    TRUSTLEVEL = 'trustlevel'
    AUTORIZAR = 'autorizar'
    REVOGAR = 'revogar'
    LOGAR = 'logar'
    
    # Módulos
    IMPORTAR = 'importar'
    EXPORTAR = 'exportar'
    MODULO = 'modulo'
    PACOTE = 'pacote'
    
    # Estruturas Avançadas
    PADRAOPROJETO = 'padraoProjeto'
    ARQUITETURA = 'arquitetura'
    EVENTODISPARAR = 'eventoDisparar'
    EVENTOOUVIR = 'eventoOuvir'
    ENTIDADE = 'entidade'
    CASOUSO = 'casoUso'
    ADAPTADOR = 'adaptador'
    
    # Operadores e símbolos
    MAIS = '+'
    MENOS = '-'
    MULTIPLICAR = '*'
    DIVIDIR = '/'
    MODULO_OPERADOR = '%'
    IGUAL = '=='
    DIFERENTE = '!='
    MAIOR = '>'
    MENOR = '<'
    MAIORIGUAL = '>='
    MENORIGUAL = '<='
    E = 'e'
    OU = 'ou'
    NAO = 'nao'
    
    ATRIBUIR = '='
    MAISIGUAL = '+='
    MENOSIGUAL = '-='
    MULTIGUAL = '*='
    DIVIGUAL = '/='
    
    # Símbolos
    PARENTESES_ABRE = '('
    PARENTESES_FECHA = ')'
    COLCHETE_ABRE = '['
    COLCHETE_FECHA = ']'
    CHAVE_ABRE = '{'
    CHAVE_FECHA = '}'
    VIRGULA = ','
    PONTO = '.'
    DOIS_PONTOS = ':'
    PONTO_VIRGULA = ';'
    SETA = '->'
    INTERROGACAO = '?'
    EXCLAMACAO = '!'
    
    # Identificadores e literais
    IDENTIFICADOR = 'IDENTIFICADOR'
    INTEIRO_LITERAL = 'INTEIRO_LITERAL'
    DECIMAL_LITERAL = 'DECIMAL_LITERAL'
    TEXTO_LITERAL = 'TEXTO_LITERAL'
    BOOLEANO_LITERAL = 'BOOLEANO_LITERAL'
    
    # Especiais
    FIM_DE_ARQUIVO = 'EOF'
    COMENTARIO = 'COMENTARIO'
    NOVA_LINHA = 'NOVA_LINHA'
    INDENTACAO = 'INDENTACAO'
    DEDENT = 'DEDENT'
    ERRO = 'ERRO'


@dataclass
class Token:
    tipo: TokenType
    valor: any
    linha: int
    coluna: int
    arquivo: Optional[str] = None
    
    def __repr__(self):
        return f"Token({self.tipo.value}, {repr(self.valor)}, {self.linha}:{self.coluna})"


class LexerError(Exception):
    def __init__(self, mensagem, linha, coluna):
        self.mensagem = mensagem
        self.linha = linha
        self.coluna = coluna
        super().__init__(f"Erro léxico na linha {linha}, coluna {coluna}: {mensagem}")


class Lexer:
    """
    Analisador Léxico para AegisX
    Converte código fonte em sequência de tokens
    """
    
    # Palavras reservadas mapeadas para seus tipos
    PALAVRAS_RESERVADAS = {
        # Controle de fluxo
        'se': TokenType.SE,
        'senao': TokenType.SENAO,
        'senaose': TokenType.SENAOSE,
        'escolha': TokenType.ESCOLHA,
        'caso': TokenType.CASO,
        'padrao': TokenType.PADRAO,
        'para': TokenType.PARA,
        'enquanto': TokenType.ENQUANTO,
        'faca': TokenType.FACA,
        'paraCada': TokenType.PARACADA,
        'quebrar': TokenType.QUEBRAR,
        'continuar': TokenType.CONTINUAR,
        'retornar': TokenType.RETORNAR,
        
        # Declarações
        'variavel': TokenType.VARIAVEL,
        'imutavel': TokenType.IMUTAVEL,
        'constante': TokenType.CONSTANTE,
        'tipo': TokenType.TIPO,
        'estrutura': TokenType.ESTRUTURA,
        'enum': TokenType.ENUM,
        'alias': TokenType.ALIAS,
        'global': TokenType.GLOBAL,
        'local': TokenType.LOCAL,
        
        # Tipos
        'inteiro': TokenType.INTEIRO,
        'decimal': TokenType.DECIMAL,
        'booleano': TokenType.BOOLEANO,
        'caractere': TokenType.CARACTERE,
        'bytes': TokenType.BYTES,
        'texto': TokenType.TEXTO,
        'lista': TokenType.LISTA,
        'tupla': TokenType.TUPLA,
        'dicionario': TokenType.DICIONARIO,
        'conjunto': TokenType.CONJUNTO,
        'vazio': TokenType.VAZIO,
        
        # Funções
        'funcao': TokenType.FUNCAO,
        'lambda': TokenType.LAMBDA,
        'decorador': TokenType.DECORADOR,
        'assincrono': TokenType.ASSINCRONO,
        'aguardar': TokenType.AGUARDAR,
        'gerador': TokenType.GERADOR,
        
        # OOP
        'classe': TokenType.CLASSE,
        'objeto': TokenType.OBJETO,
        'construtor': TokenType.CONSTRUTOR,
        'herda': TokenType.HERDA,
        'interface': TokenType.INTERFACE,
        'abstrata': TokenType.ABSTRATA,
        'publico': TokenType.PUBLICO,
        'privado': TokenType.PRIVADO,
        'protegido': TokenType.PROTEGIDO,
        'estatico': TokenType.ESTATICO,
        'final': TokenType.FINAL,
        'virtual': TokenType.VIRTUAL,
        'sobrescrever': TokenType.SOBRESCREVER,
        'isto': TokenType.ISTO,
        
        # Tratamento de erros
        'tentar': TokenType.TENTAR,
        'capturar': TokenType.CAPTURAR,
        'finalmente': TokenType.FINALMENTE,
        'lancar': TokenType.LANCAR,
        'excecao': TokenType.EXCECAO,
        'excecaoSeguranca': TokenType.EXCECAOSEGURANCA,
        'excecaoPermissao': TokenType.EXCECAOPERMISSAO,
        'excecaoSandbox': TokenType.EXCECAOSANDBOX,
        
        # Concorrência
        'thread': TokenType.THREAD,
        'processo': TokenType.PROCESSO,
        'mutex': TokenType.MUTEX,
        'bloquear': TokenType.BLOQUEAR,
        'desbloquear': TokenType.DESBLOQUEAR,
        'evento': TokenType.EVENTO,
        'canal': TokenType.CANAL,
        'paralelo': TokenType.PARALELO,
        
        # Memória
        'alocar': TokenType.ALOCAR,
        'liberar': TokenType.LIBERAR,
        'heap': TokenType.HEAP,
        'pilha': TokenType.PILHA,
        'ponteiroSeguro': TokenType.PONTECIROSEGURO,
        
        # Segurança
        'permissao': TokenType.PERMISSAO,
        'auditar': TokenType.AUDITAR,
        'politica': TokenType.POLITICA,
        'sandbox': TokenType.SANDBOX,
        'isolado': TokenType.ISOLADO,
        'trustlevel': TokenType.TRUSTLEVEL,
        'autorizar': TokenType.AUTORIZAR,
        'revogar': TokenType.REVOGAR,
        'logar': TokenType.LOGAR,
        
        # Módulos
        'importar': TokenType.IMPORTAR,
        'exportar': TokenType.EXPORTAR,
        'modulo': TokenType.MODULO,
        'pacote': TokenType.PACOTE,
        
        # Estruturas Avançadas
        'padraoProjeto': TokenType.PADRAOPROJETO,
        'arquitetura': TokenType.ARQUITETURA,
        'eventoDisparar': TokenType.EVENTODISPARAR,
        'eventoOuvir': TokenType.EVENTOOUVIR,
        'entidade': TokenType.ENTIDADE,
        'casoUso': TokenType.CASOUSO,
        'adaptador': TokenType.ADAPTADOR,
        
        # Literais
        'verdadeiro': TokenType.BOOLEANO_LITERAL,
        'falso': TokenType.BOOLEANO_LITERAL,
        'nulo': TokenType.BOOLEANO_LITERAL,
    }
    
    def __init__(self, source_code: str, filename: str = None):
        self.source_code = source_code
        self.filename = filename
        self.posicao = 0
        self.linha = 1
        self.coluna = 1
        self.tokens: List[Token] = []
        
        # Para rastreamento de indentação
        self.indent_stack = [0]
        self.prev_token_type = None
        
    def tokenize(self) -> List[Token]:
        """Tokeniza todo o código fonte"""
        while not self._is_fim():
            self._skip_whitespace()
            if self._is_fim():
                break
                
            token = self._proximo_token()
            if token:
                self.tokens.append(token)
                
        # Adicionar token de fim de arquivo
        self.tokens.append(Token(
            TokenType.FIM_DE_ARQUIVO,
            None,
            self.linha,
            self.coluna
        ))
        
        # Processar indentação
        self._process_indentation()
        
        return self.tokens
    
    def _is_fim(self) -> bool:
        return self.posicao >= len(self.source_code)
    
    def _caractere_atual(self) -> str:
        if self._is_fim():
            return '\0'
        return self.source_code[self.posicao]
    
    def _proximo_caractere(self, offset: int = 1) -> str:
        pos = self.posicao + offset
        if pos >= len(self.source_code):
            return '\0'
        return self.source_code[pos]
    
    def _avancar(self, n: int = 1):
        for _ in range(n):
            if self._caractere_atual() == '\n':
                self.linha += 1
                self.coluna = 1
            else:
                self.coluna += 1
            self.posicao += 1
    
    def _skip_whitespace(self):
        """Pula espaços em branco, mas conta novas linhas"""
        while not self._is_fim():
            char = self._caractere_atual()
            if char in ' \t':
                self._avancar()
            elif char == '#':
                self._skip_comment()
            elif char == '\n':
                self._avancar()
            else:
                break
    
    def _skip_comment(self):
        """Pula comentários"""
        while not self._is_fim() and self._caractere_atual() != '\n':
            self._avancar()
    
    def _proximo_token(self) -> Optional[Token]:
        """Determina o próximo token"""
        char = self._caractere_atual()
        
        # Identificadores e palavras reservadas
        if char.isalpha() or char == '_':
            return self._read_identifier()
        
        # Números
        if char.isdigit():
            return self._read_number()
        
        # Strings (texto)
        if char in ('"', "'"):
            return self._read_string()
        
        # Operadores compostos
        if char == '=':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.IGUAL, '==', self.linha, self.coluna - 1)
            elif self._proximo_caractere() == '>':
                self._avancar()
                return Token(TokenType.SETA, '->', self.linha, self.coluna - 1)
            return Token(TokenType.ATRIBUIR, '=', self.linha, self.coluna)
        
        if char == '!':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.DIFERENTE, '!=', self.linha, self.coluna - 1)
            return Token(TokenType.EXCLAMACAO, '!', self.linha, self.coluna)
        
        if char == '>':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.MAIORIGUAL, '>=', self.linha, self.coluna - 1)
            return Token(TokenType.MAIOR, '>', self.linha, self.coluna)
        
        if char == '<':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.MENORIGUAL, '<=', self.linha, self.coluna - 1)
            return Token(TokenType.MENOR, '<', self.linha, self.coluna)
        
        if char == '+':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.MAISIGUAL, '+=', self.linha, self.coluna - 1)
            return Token(TokenType.MAIS, '+', self.linha, self.coluna)
        
        if char == '-':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.MENOSIGUAL, '-=', self.linha, self.coluna - 1)
            elif self._proximo_caractere() == '>':
                self._avancar()
                return Token(TokenType.SETA, '->', self.linha, self.coluna - 1)
            return Token(TokenType.MENOS, '-', self.linha, self.coluna)
        
        if char == '*':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.MULTIGUAL, '*=', self.linha, self.coluna - 1)
            return Token(TokenType.MULTIPLICAR, '*', self.linha, self.coluna)
        
        if char == '/':
            if self._proximo_caractere() == '=':
                self._avancar()
                return Token(TokenType.DIVIGUAL, '/=', self.linha, self.coluna - 1)
            return Token(TokenType.DIVIDIR, '/', self.linha, self.coluna)
        
        if char == '%':
            return Token(TokenType.MODULO, '%', self.linha, self.coluna)
        
        # Símbolos
        symbol_map = {
            '(': TokenType.PARENTESES_ABRE,
            ')': TokenType.PARENTESES_FECHA,
            '[': TokenType.COLCHETE_ABRE,
            ']': TokenType.COLCHETE_FECHA,
            '{': TokenType.CHAVE_ABRE,
            '}': TokenType.CHAVE_FECHA,
            ',': TokenType.VIRGULA,
            '.': TokenType.PONTO,
            ':': TokenType.DOIS_PONTOS,
            ';': TokenType.PONTO_VIRGULA,
            '?': TokenType.INTERROGACAO,
        }
        
        if char in symbol_map:
            token = Token(symbol_map[char], char, self.linha, self.coluna)
            self._avancar()
            return token
        
        # Caractere desconhecido
        raise LexerError(f"Caractere desconhecido: {repr(char)}", self.linha, self.coluna)
    
    def _read_identifier(self) -> Token:
        """Lê um identificador ou palavra reservada"""
        start_col = self.coluna
        valor = ''
        
        while not self._is_fim():
            char = self._caractere_atual()
            if char.isalnum() or char == '_':
                valor += char
                self._avancar()
            else:
                break
        
        # Verificar se é palavra reservada
        token_type = self.PALAVRAS_RESERVADAS.get(valor, TokenType.IDENTIFICADOR)
        
        # Tratamento especial para booleanos
        if token_type == TokenType.BOOLEANO_LITERAL:
            if valor == 'verdadeiro':
                valor = True
            elif valor == 'falso':
                valor = False
            else:
                valor = None
        
        return Token(token_type, valor, self.linha, start_col)
    
    def _read_number(self) -> Token:
        """Lê um número inteiro ou decimal"""
        start_col = self.coluna
        valor = ''
        is_decimal = False
        
        while not self._is_fim():
            char = self._caractere_atual()
            if char.isdigit():
                valor += char
                self._avancar()
            elif char == '.' and not is_decimal:
                is_decimal = True
                valor += char
                self._avancar()
            else:
                break
        
        if is_decimal:
            return Token(TokenType.DECIMAL_LITERAL, float(valor), self.linha, start_col)
        else:
            return Token(TokenType.INTEIRO_LITERAL, int(valor), self.linha, start_col)
    
    def _read_string(self) -> Token:
        """Lê uma string (texto)"""
        quote = self._caractere_atual()
        start_col = self.coluna
        self._avancar()  # Pular aspa inicial
        
        valor = ''
        while not self._is_fim() and self._caractere_atual() != quote:
            char = self._caractere_atual()
            if char == '\\':
                self._avancar()
                escape = self._caractere_atual()
                escape_map = {
                    'n': '\n',
                    't': '\t',
                    'r': '\r',
                    '\\': '\\',
                    "'": "'",
                    '"': '"',
                }
                valor += escape_map.get(escape, escape)
            else:
                valor += char
            self._avancar()
        
        if self._caractere_atual() == quote:
            self._avancar()  # Pular aspa final
        
        return Token(TokenType.TEXTO_LITERAL, valor, self.linha, start_col)
    
    def _process_indentation(self):
        """Processa indentação e adiciona tokens de INDENT/DEDENT"""
        new_tokens = []
        
        for i, token in enumerate(self.tokens):
            # Encontrar token de nova linha
            if token.valor == '\n' or token.tipo == TokenType.DOIS_PONTOS:
                # Verificar próximo token não-whitespace
                j = i + 1
                while j < len(self.tokens) and self.tokens[j].tipo in (
                    TokenType.NOVA_LINHA, TokenType.COMENTARIO
                ):
                    j += 1
                
                if j < len(self.tokens):
                    next_token = self.tokens[j]
                    # Aqui seria o cálculo de indentação
                    # Por simplicidade, não adicionamos tokens de indentação
                    pass
                    
            new_tokens.append(token)
        
        self.tokens = new_tokens


def tokenize(source_code: str) -> List[Token]:
    """Função de conveniência para tokenizar código"""
    lexer = Lexer(source_code)
    return lexer.tokenize()


if __name__ == '__main__':
    # Teste rápido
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
    for token in tokens:
        print(token)
