# AegisX - Cybersecurity Programming Language
# Main entry point

import sys
import os
import argparse
from pathlib import Path
import shutil

from compiler.lexer import Lexer
from compiler.parser import Parser
from compiler.semantic import SemanticAnalyzer
from compiler.optimizer import Optimizer
from compiler.codegen import CodeGenerator
from vm.machine import VirtualMachine
from security.sandbox import Sandbox
from security.permissions import PermissionManager
from security.audit import AuditLogger


class AegisXProjectCreator:
    """Cria projetos de cibersegurança AegisX"""
    
    # Estrutura de projetos disponíveis
    PROJETOS = {
        'scanner': {
            'nome': 'Scanner de Rede',
            'descricao': 'Projeto para varredura de rede e portas',
            'arquivos': {
                'main.aegisx': '''# AegisX - Scanner de Rede
# Requer permissao: security.net.scan

permissao "security.net.scan"

funcao principal() {
    imprimir("=== Scanner de Rede ===")
    variavel alvo = "192.168.1.1"
    variavel portas = [22, 80, 443, 3306, 8080]
    
    paraCada porta em portas {
        variavel resultado = escanear_porta(alvo, porta)
        imprimir(alvo + ":" + texto(porta) + " - " + resultado)
    }
}

funcao escanear_porta(alvo: texto, porta: inteiro) -> texto {
    retornar "fechada"
}

principal()
''',
                'scanner.aegisx': '''# Modulo de Scanner

funcao iniciar_scanner(alvo: texto) {
    logar("Scanner iniciado para: " + alvo)
}

funcao finalizar_scanner() {
    logar("Scanner finalizado")
}
''',
                'README.md': '''# Projeto Scanner de Rede

## Descrição
Projeto de scanner de rede para AegisX.

## Uso
```bash
python aegisx.py main.aegisx
```

## Permissões Required
- security.net.scan
'''
            }
        },
        'crypto': {
            'nome': 'Sistema de Criptografia',
            'descricao': 'Projeto para criptografia e hash de senhas',
            'arquivos': {
                'main.aegisx': '''# AegisX - Sistema de Criptografia
# Requer permissao: security.crypto.hash

permissao "security.crypto.hash"

funcao principal() {
    imprimir("=== Sistema de Criptografia ===")
    
    variavel senha = "minhaSenha123"
    variavel hash = gerar_hash(senha)
    
    imprimir("Senha: " + senha)
    imprimir("Hash: " + hash)
    
    variavel verificada = verificar_senha(senha, hash)
    imprimir("Verificada: " + texto(verificada))
}

funcao gerar_hash(texto: texto) -> texto {
    variavel resultado = 0
    para variavel i = 0; i < tamanho(texto); i = i + 1 {
        resultado = resultado + i
    }
    retornar texto(resultado)
}

funcao verificar_senha(senha: texto, hash_original: texto) -> booleano {
    variavel hash_novo = gerar_hash(senha)
    retornar hash_novo == hash_original
}

principal()
''',
                'crypto.aegisx': '''# Modulo de Criptografia

funcao cifrar_cesar(texto: texto, chave: inteiro) -> texto {
    retornar texto
}

funcao decifrar_cesar(texto: texto, chave: inteiro) -> texto {
    retornar texto
}
''',
                'README.md': '''# Projeto Sistema de Criptografia

## Descrição
Sistema de criptografia para AegisX.

## Uso
```bash
python aegisx.py main.aegisx
```
'''
            }
        },
        'audit': {
            'nome': 'Sistema de Auditoria',
            'descricao': 'Projeto para logs e auditoria de segurança',
            'arquivos': {
                'main.aegisx': '''# AegisX - Sistema de Auditoria

funcao principal() {
    imprimir("=== Sistema de Auditoria ===")
    
    logar("Sistema iniciado")
    logar("Usuario acessou o sistema")
    logar("Operacao realizada com sucesso")
    
    variavel eventos = [
        "login",
        "logout",
        "acesso_dados"
    ]
    
    paraCada evento em eventos {
        registrar_evento(evento)
    }
}

funcao registrar_evento(tipo: texto) {
    variavel mensagem = "Evento: " + tipo + " - " + obter_timestamp()
    logar(mensagem)
}

funcao obter_timestamp() -> texto {
    retornar "2024-01-01 00:00:00"
}

principal()
''',
                'README.md': '''# Projeto Sistema de Auditoria

## Descrição
Sistema de auditoria e logs para AegisX.

## Uso
```bash
python aegisx.py main.aegisx
```
'''
            }
        },
        'auth': {
            'nome': 'Sistema de Autenticação',
            'descricao': 'Projeto para autenticação e controle de acesso',
            'arquivos': {
                'main.aegisx': '''# AegisX - Sistema de Autenticacao

funcao principal() {
    imprimir("=== Sistema de Autenticacao ===")
    
    variavel usuario = "admin"
    variavel senha = "senha123"
    
    variavel resultado = autenticar(usuario, senha)
    imprimir("Login: " + texto(resultado))
    
    resultado = verificar_admin(usuario)
    imprimir("Admin: " + texto(resultado))
}

funcao autenticar(usuario: texto, senha: texto) -> booleano {
    se senha == "senha123" {
        logar("Login bem-sucedido para: " + usuario)
        retornar verdadeiro
    }
    logar("Falha de login para: " + usuario)
    retornar falso
}

funcao verificar_admin(usuario: texto) -> booleano {
    retornar usuario == "admin"
}

principal()
''',
                'README.md': '''# Projeto Sistema de Autenticação

## Descrição
Sistema de autenticação e controle de acesso.

## Uso
```bash
python aegisx.py main.aegisx
```
'''
            }
        },
        'vulnerability': {
            'nome': 'Analisador de Vulnerabilidades',
            'descricao': 'Projeto para análise básica de vulnerabilidades',
            'arquivos': {
                'main.aegisx': '''# AegisX - Analisador de Vulnerabilidades

funcao principal() {
    imprimir("=== Analisador de Vulnerabilidades ===")
    
    variavel entradas_teste = [
        "dados normais",
        "<script>alert('xss')</script>",
        "'; DROP TABLE users;--"
    ]
    
    paraCada entrada em entradas_teste {
        variavel vulneravel = verificar_vulnerabilidade(entrada)
        imprimir("Entrada: " + entrada)
        imprimir("Vulneravel: " + texto(vulneravel))
    }
}

funcao verificar_vulnerabilidade(entrada: texto) -> booleano {
    se tamanho(entrada) > 100 {
        retornar falso
    }
    retornar verdadeiro
}

principal()
''',
                'README.md': '''# Projeto Analisador de Vulnerabilidades

## Descrição
Analisador básico de vulnerabilidades.

## Uso
```bash
python aegisx.py main.aegisx
```
'''
            }
        },
        'firewall': {
            'nome': 'Simulador de Firewall',
            'descricao': 'Projeto para simulação de regras de firewall',
            'arquivos': {
                'main.aegisx': '''# AegisX - Simulador de Firewall

funcao principal() {
    imprimir("=== Simulador de Firewall ===")
    
    variavel regras = [
        {"acao": "permitir", "porta": 80, "protocolo": "TCP"},
        {"acao": "permitir", "porta": 443, "protocolo": "TCP"},
        {"acao": "bloquear", "porta": 23, "protocolo": "TCP"}
    ]
    
    variavel pacote_teste = {"ip": "192.168.1.1", "porta": 80, "protocolo": "TCP"}
    
    paraCada regra em regras {
        variavel resultado = aplicar_regra(pacote_teste, regra)
        imprimir("Regra aplicada: " + texto(resultado))
    }
}

funcao aplicar_regra(pacote: texto, regra: texto) -> booleano {
    retornar verdadeiro
}

principal()
''',
                'README.md': '''# Projeto Simulador de Firewall

## Descrição
Simulador de regras de firewall.

## Uso
```bash
python aegisx.py main.aegisx
```
'''
            }
        },
        'template': {
            'nome': 'Projeto Vazio (Template)',
            'descricao': 'Projeto base vazio para começar do zero',
            'arquivos': {
                'main.aegisx': '''# AegisX - Projeto Base

imprimir("=== Meu Projeto AegisX ===")
imprimir("Ola, mundo!")
imprimir("Projeto criado com sucesso!")
''',
                'README.md': '''# Meu Projeto AegisX

## Descrição
Projeto criado com AegisX.

## Uso
```bash
python aegisx.py -i main.aegisx
```
'''
            }
        }
    }
    
    @staticmethod
    def criar_projeto(nome_projeto: str, tipo: str, destino: str = None):
        """Cria um novo projeto de cibersegurança"""
        
        if tipo not in AegisXProjectCreator.PROJETOS:
            print(f"Erro: Tipo '{tipo}' não encontrado")
            print(f"Tipos disponíveis: {', '.join(AegisXProjectCreator.PROJETOS.keys())}")
            return False
        
        projeto = AegisXProjectCreator.PROJETOS[tipo]
        
        # Determinar diretório de destino
        if destino is None:
            destino = nome_projeto
        
        # Verificar se diretório já existe
        if os.path.exists(destino):
            print(f"Erro: Diretório '{destino}' já existe")
            resposta = input("Deseja sobrescrever? (s/n): ")
            if resposta.lower() != 's':
                print("Operação cancelada")
                return False
            shutil.rmtree(destino)
        
        # Criar diretório
        os.makedirs(destino, exist_ok=True)
        
        # Criar estrutura de arquivos
        for nome_arquivo, conteudo in projeto['arquivos'].items():
            caminho = os.path.join(destino, nome_arquivo)
            with open(caminho, 'w', encoding='utf-8') as f:
                f.write(conteudo)
        
        print(f"\n[OK] Projeto '{projeto['nome']}' criado com sucesso!")
        print(f"  Diretorio: {destino}")
        print(f"  Arquivos:")
        for nome_arquivo in projeto['arquivos'].keys():
            print(f"    - {nome_arquivo}")
        
        return True
    
    @staticmethod
    def listar_projetos():
        """Lista todos os tipos de projetos disponíveis"""
        print("\n=== Tipos de Projetos Disponíveis ===\n")
        for chave, projeto in AegisXProjectCreator.PROJETOS.items():
            print(f"  {chave:20} - {projeto['nome']}")
            print(f"  {'':20}   {projeto['descricao']}\n")


class AegisX:
    def __init__(self, verbose=False, debug=False):
        self.verbose = verbose
        self.debug = debug
        self.permission_manager = PermissionManager()
        self.sandbox = Sandbox(self.permission_manager)
        self.audit = AuditLogger()
        
    def compile(self, source_file, output_file=None):
        if self.verbose:
            print(f"[AegisX] Compilando: {source_file}")
        
        with open(source_file, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        if self.debug:
            print(f"[DEBUG] Código fonte lido: {len(source_code)} caracteres")
        
        # Lexer - Análise léxica
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        
        if self.debug:
            print(f"[DEBUG] Tokens gerados: {len(tokens)}")
            for i, token in enumerate(tokens[:10]):
                print(f"  {i}: {token}")
        
        # Parser - Análise sintática
        parser = Parser(tokens)
        ast = parser.parse()
        
        if self.debug:
            print(f"[DEBUG] AST gerado: {ast}")
        
        # Analisador Semântico
        semantic = SemanticAnalyzer()
        ast = semantic.analyze(ast)
        
        if self.debug:
            print(f"[DEBUG] Análise semântica concluída")
        
        # Otimizador
        optimizer = Optimizer()
        ast = optimizer.optimize(ast)
        
        if self.debug:
            print(f"[DEBUG] Otimização concluída")
        
        # Gerador de Bytecode
        codegen = CodeGenerator()
        bytecode = codegen.generate(ast)
        
        if self.verbose:
            print(f"[AegisX] Bytecode gerado: {len(bytecode)} instruções")
        
        # Salvar arquivo .agx
        if output_file is None:
            output_file = source_file.replace('.agx', '.agx')
        else:
            output_file = output_file
            
        self._save_bytecode(bytecode, output_file)
        
        if self.verbose:
            print(f"[AegisX] Arquivo compilado: {output_file}")
            
        return output_file
    
    def _save_bytecode(self, bytecode, output_file):
        with open(output_file, 'wb') as f:
            # Header
            f.write(b'AEGX')
            f.write((1).to_bytes(2, 'big'))  # Version
            
            # Bytecode
            for instr in bytecode:
                f.write(instr)
    
    def run(self, file_or_bytecode, trust_level='low', permissions=None):
        if self.verbose:
            print(f"[AegisX] Executando: {file_or_bytecode}")
            print(f"[AegisX] Trust Level: {trust_level}")
        
        # Configurar permissões
        if permissions:
            for perm in permissions:
                self.permission_manager.grant(perm)
        
        self.permission_manager.set_trust_level(trust_level)
        
        # Carregar bytecode
        bytecode = self._load_bytecode(file_or_bytecode)
        
        # Criar VM
        vm = VirtualMachine(
            bytecode, 
            sandbox=self.sandbox,
            permission_manager=self.permission_manager,
            audit_logger=self.audit,
            verbose=self.verbose,
            debug=self.debug
        )
        
        # Executar
        result = vm.run()
        
        if self.verbose:
            print(f"[AegisX] Execução concluída")
            
        return result
    
    def _load_bytecode(self, filename):
        with open(filename, 'rb') as f:
            # Verificar header
            header = f.read(4)
            if header != b'AEGX':
                raise ValueError("Arquivo bytecode inválido")
            
            version = int.from_bytes(f.read(2), 'big')
            
            # Ler bytecode
            bytecode = f.read()
            
        return bytecode
    
    def interpret(self, source_code, trust_level='low', permissions=None):
        if self.verbose:
            print(f"[AegisX] Interpretando código fonte")
        
        # Configurar permissões
        if permissions:
            for perm in permissions:
                self.permission_manager.grant(perm)
        
        self.permission_manager.set_trust_level(trust_level)
        
        # Lexer
        lexer = Lexer(source_code)
        tokens = lexer.tokenize()
        
        # Parser
        parser = Parser(tokens)
        ast = parser.parse()
        
        # Semântico
        semantic = SemanticAnalyzer()
        ast = semantic.analyze(ast)
        
        # Otimizador
        optimizer = Optimizer()
        ast = optimizer.optimize(ast)
        
        # Gerador de bytecode
        codegen = CodeGenerator()
        try:
            bytecode = codegen.generate(ast)
            vm.constantes = codegen.constantes
        except Exception as e:
            # Se falhar, usar interpretador simples
            if self.verbose:
                print(f"[AegisX] Usando interpretador simples: {e}")
            return self._interpretador_simples(source_code)
        
        return vm.run()
    
    def _interpretador_simples(self, codigo):
        """Interpretador simples para código básico AegisX"""
        
        linhas = codigo.strip().split('\n')
        
        funcoes = {}
        funcao_atual = None
        corpo_atual = []
        
        # Primeira pass: encontrar funções
        for linha in linhas:
            linha = linha.strip()
            
            if linha.startswith('funcao '):
                if funcao_atual:
                    funcoes[funcao_atual] = corpo_atual
                
                parte = linha.replace('funcao ', '')
                if '(' in parte:
                    nome_funcao = parte.split('(')[0].strip()
                else:
                    nome_funcao = parte.split('{')[0].strip()
                
                funcao_atual = nome_funcao
                corpo_atual = []
            
            elif linha.startswith('}') or linha == '' or linha.startswith('#'):
                continue
            elif funcao_atual:
                corpo_atual.append(linha)
        
        if funcao_atual:
            funcoes[funcao_atual] = corpo_atual
        
        # Executar função 'principal'
        if 'principal' in funcoes:
            self._executar_funcao_simples(funcoes, 'principal')
        else:
            for nome, corpo in funcoes.items():
                self._executar_funcao_simples(funcoes, nome)
    
    def _executar_funcao_simples(self, funcoes, nome):
        """Executa uma função no interpretador simples"""
        corpo = funcoes.get(nome, [])
        variaveis = {}
        
        for linha in corpo:
            linha = linha.strip()
            if not linha:
                continue
            
            # Declarar variável
            if linha.startswith('variavel '):
                parte = linha.replace('variavel ', '')
                if '=' in parte:
                    nome_var, valor = parte.split('=', 1)
                    nome_var = nome_var.strip()
                    valor = valor.strip()
                    
                    # Converter para tipo adequado
                    if valor.startswith('"') and valor.endswith('"'):
                        valor = valor[1:-1]
                    elif valor.isdigit():
                        valor = int(valor)
                    elif valor == 'verdadeiro':
                        valor = True
                    elif valor == 'falso':
                        valor = False
                    
                    variaveis[nome_var] = valor
            
            # Imprimir
            elif linha.startswith('imprimir('):
                inicio = linha.find('(') + 1
                fim = linha.rfind(')')
                conteudo = linha[inicio:fim].strip()
                
                # Avaliar expressão
                resultado = self._avaliar_expressao_simples(conteudo, variaveis)
                print(resultado)


    def _avaliar_expressao_simples(self, expr, variaveis):
        """Avalia expressão simples"""
        expr = expr.strip()
        
        # String literal
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        # Concatenação com +
        if '+' in expr and '"' in expr:
            partes = expr.split('+')
            resultado = ''
            for parte in partes:
                parte = parte.strip()
                if parte in variaveis:
                    resultado += str(variaveis[parte])
                elif parte.startswith('"') and parte.endswith('"'):
                    resultado += parte[1:-1]
                else:
                    resultado += parte
            return resultado
        
        # Converter texto()
        if expr.startswith('texto('):
            arg = expr[5:-1].strip()
            if arg in variaveis:
                return str(variaveis[arg])
            return str(arg)
        
        # Variável
        if expr in variaveis:
            return variaveis[expr]
        
        return expr


def main():
    parser = argparse.ArgumentParser(description='AegisX - Cybersecurity Programming Language')
    parser.add_argument('file', nargs='?', help='Arquivo .agx ou .aegisx para compilar/executar')
    parser.add_argument('-c', '--compile', action='store_true', help='Apenas compilar')
    parser.add_argument('-r', '--run', action='store_true', help='Executar arquivo')
    parser.add_argument('-i', '--interpret', action='store_true', help='Interpretar código fonte')
    parser.add_argument('-o', '--output', help='Arquivo de saída')
    parser.add_argument('-t', '--trust', default='low', choices=['low', 'medium', 'high', 'root-lab'], 
                        help='Nível de confiança')
    parser.add_argument('-p', '--permissions', nargs='*', help='Permissões a conceder')
    parser.add_argument('-v', '--verbose', action='store_true', help='Modo verboso')
    parser.add_argument('-d', '--debug', action='store_true', help='Modo debug')
    
    # Comandos de projeto
    parser.add_argument('--new', '--criar-projeto', dest='criar_projeto', 
                       nargs=2, metavar=('NOME', 'TIPO'),
                       help='Criar novo projeto de cibersegurança (tipos: scanner, crypto, audit, auth, vulnerability, firewall, template)')
    parser.add_argument('--list-projects', '--listar-projetos', action='store_true',
                       help='Listar tipos de projetos disponíveis')
    
    # Comandos novos
    parser.add_argument('--debug-cmd', dest='debug_cmd', action='store_true', help='Iniciar debugger interativo')
    parser.add_argument('--profile', action='store_true', help='Executar com profiler')
    parser.add_argument('--test', action='store_true', help='Executar testes')
    
    args = parser.parse_args()
    
    # Comando: criar projeto
    if args.criar_projeto:
        nome_projeto, tipo_projeto = args.criar_projeto
        AegisXProjectCreator.criar_projeto(nome_projeto, tipo_projeto)
        return
    
    # Comando: listar projetos
    if args.list_projects:
        AegisXProjectCreator.listar_projetos()
        return
    
    aegisx = AegisX(verbose=args.verbose, debug=args.debug)
    
    if args.interpret:
        if not args.file:
            print("Erro: -i requer um arquivo de código fonte")
            sys.exit(1)
        
        with open(args.file, 'r', encoding='utf-8') as f:
            source = f.read()
        
        result = aegisx.interpret(source, trust_level=args.trust, permissions=args.permissions)
        if result is not None:
            print(result)
        return
    
    if args.compile and args.file:
        aegisx.compile(args.file, args.output)
        return
    
    if args.run and args.file:
        result = aegisx.run(args.file, trust_level=args.trust, permissions=args.permissions)
        if result is not None:
            print(result)
        return
    
    if args.file:
        # Auto-detectar tipo de arquivo
        if args.file.endswith('.agx'):
            result = aegisx.run(args.file, trust_level=args.trust, permissions=args.permissions)
            if result is not None:
                print(result)
        else:
            output = aegisx.compile(args.file, args.output)
            if not args.compile:
                result = aegisx.run(output, trust_level=args.trust, permissions=args.permissions)
                if result is not None:
                    print(result)
        return
    
    # REPL interativo
    print("AegisX v1.0 - Cybersecurity Programming Language")
    print("Digite 'sair' para encerrar")
    print("-" * 50)
    
    while True:
        try:
            code = input("aegisx> ")
            if code.strip().lower() in ('sair', 'exit', 'quit'):
                break
            if not code.strip():
                continue
                
            result = aegisx.interpret(code, trust_level=args.trust, permissions=args.permissions)
            if result is not None:
                print(result)
        except KeyboardInterrupt:
            print("\nEncerrando...")
            break
        except Exception as e:
            print(f"Erro: {e}")


if __name__ == '__main__':
    main()
