# AegisX - Executor Avançado
# Executa código AegisX com suporte a funções, classes, exceções, etc.

import re
import sys
import traceback
from typing import Any, Dict, List, Optional, Callable


class AegisRuntimeError(Exception):
    """Erro em tempo de execução AegisX"""
    pass


class AegisBreak(Exception):
    """Break de loop"""
    pass


class AegisContinue(Exception):
    """Continue de loop"""
    pass


class AegisReturn(Exception):
    """Retorno de função"""
    def __init__(self, valor):
        self.valor = valor
        super().__init__()


class Executor:
    """Executor de código AegisX"""
    
    def __init__(self):
        self.variaveis: Dict[str, Any] = {}
        self.funcoes: Dict[str, Callable] = {}
        self.classes: Dict[str, type] = {}
        self.objetos: Dict[str, Any] = {}
        
        self.output: List[str] = []
        self.escopo: List[Dict[str, Any]] = [{}]
        
        self._init_builtins()
    
    def _init_builtins(self):
        """Inicializa funções built-in"""
        self.funcoes['imprimir'] = self._print
        self.funcoes['logar'] = self._log
        self.funcoes['tamanho'] = self._len
        self.funcoes['tipo'] = self._type
        self.funcoes['inteiro'] = self._int
        self.funcoes['decimal'] = self._float
        self.funcoes['texto'] = self._str
        self.funcoes['booleano'] = self._bool
        self.funcoes['lista'] = self._list
        self.funcoes['dicionario'] = self._dict
        self.funcoes['entrada'] = self._input
        self.funcoes['aleatorio'] = self._random
        self.funcoes['ordenar'] = self._sort
        self.funcoes['reverter'] = self._reverse
        self.funcoes['abs'] = self._abs
        self.funcoes['arredondar'] = self._round
        self.funcoes['maximo'] = self._max
        self.funcoes['minimo'] = self._min
        self.funcoes['soma'] = self._sum
        self.funcoes['media'] = self._avg
        
        self.variaveis.update(self.funcoes)
    
    def executar(self, codigo: str) -> List[str]:
        """Executa código AegisX"""
        linhas = self._preprocessar(codigo)
        
        i = 0
        while i < len(linhas):
            try:
                i = self._executar_linha(linhas, i)
            except AegisReturn as e:
                self.variaveis['__return__'] = e.valor
                break
            except AegisBreak:
                break
            except AegisContinue:
                raise
            except Exception as e:
                print(f"Erro: {e}")
                self.output.append(f"Erro: {e}")
                break
            
            i += 1
        
        return self.output
    
    def _preprocessar(self, codigo: str) -> List[str]:
        """Preprocessa código - remove comments, etc"""
        linhas = codigo.strip().split('\n')
        resultado = []
        
        for linha in linhas:
            linha = linha.strip()
            if not linha or linha.startswith('#'):
                continue
            resultado.append(linha)
        
        return resultado
    
    def _executar_linha(self, linhas: List[str], indice: int) -> int:
        """Executa uma linha"""
        linha = linhas[indice]
        
        # Try/Catch
        if linha.startswith('tentar'):
            return self._executar_try(linhas, indice)
        
        # While loop
        if linha.startswith('enquanto'):
            return self._executar_while(linhas, indice)
        
        # For loop
        if linha.startswith('para '):
            return self._executar_for(linhas, indice)
        
        # If statement
        if linha.startswith('se '):
            return self._executar_if(linhas, indice)
        
        # Function definition
        if linha.startswith('funcao '):
            return self._definir_funcao(linhas, indice)
        
        # Return
        if linha.startswith('retornar'):
            return self._executar_return(linha, indice)
        
        # Break
        if linha == 'quebrar':
            raise AegisBreak()
        
        # Continue
        if linha == 'continuar':
            raise AegisContinue()
        
        # Variable declaration
        if linha.startswith('variavel ') or linha.startswith('inteiro ') or \
           linha.startswith('decimal ') or linha.startswith('texto ') or \
           linha.startswith('booleano '):
            self._declarar_variavel(linha)
            return indice
        
        # Function call
        if '(' in linha and not linha.startswith('funcao'):
            self._chamar_funcao(linha)
            return indice
        
        # Assignment
        if '=' in linha and not linha.startswith('se '):
            self._atribuir(linha)
            return indice
        
        return indice
    
    def _declarar_variavel(self, linha: str):
        """Declara variável"""
        linha = linha.replace('variavel ', '').replace('inteiro ', '') \
                   .replace('decimal ', '').replace('texto ', '') \
                   .replace('booleano ', '')
        
        if '=' in linha:
            nome, valor = linha.split('=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            self.variaveis[nome] = valor
            self.escopo[-1][nome] = valor
    
    def _atribuir(self, linha: str):
        """Atribui valor a variável"""
        if '+=' in linha:
            nome, valor = linha.split('+=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            if nome in self.variaveis:
                self.variaveis[nome] += valor
        elif '-=' in linha:
            nome, valor = linha.split('-=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            if nome in self.variaveis:
                self.variaveis[nome] -= valor
        else:
            nome, valor = linha.split('=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            self.variaveis[nome] = valor
    
    def _chamar_funcao(self, linha: str):
        """Chama função"""
        match = re.match(r'(\w+)\((.*)\)', linha)
        if not match:
            return
        
        nome = match.group(1)
        args_str = match.group(2)
        
        if nome == 'imprimir':
            self._print([self._avaliar(arg) for arg in self._parse_args(args_str)])
            return
        
        if nome in self.funcoes:
            args = [self._avaliar(arg) for arg in self._parse_args(args_str)]
            resultado = self.funcoes[nome](args)
            if resultado is not None:
                self.output.append(str(resultado))
    
    def _parse_args(self, args_str: str) -> List[str]:
        """Parse arguments"""
        if not args_str.strip():
            return []
        
        args = []
        atual = ''
        profundidade = 0
        
        for char in args_str:
            if char in '([':
                profundidade += 1
                atual += char
            elif char in ')]':
                profundidade -= 1
                atual += char
            elif char == ',' and profundidade == 0:
                args.append(atual.strip())
                atual = ''
            else:
                atual += char
        
        if atual.strip():
            args.append(atual.strip())
        
        return args
    
    def _executar_if(self, linhas: List[str], indice: int) -> int:
        """Executa estrutura se"""
        linha = linhas[indice]
        
        # Parse condition
        match = re.match(r'se\s*\((.+)\)', linha)
        if not match:
            return indice
        
        condicao = match.group(1).strip()
        valor_condicao = self._avaliar(condicao)
        
        # Find blocks
        bloco_entao = []
        i = indice + 1
        
        while i < len(linhas):
            l = linhas[i].strip()
            if l == '}':
                break
            if l.startswith('senao') or l.startswith('senaose'):
                break
            if l:
                bloco_entao.append(l)
            i += 1
        
        if self._to_bool(valor_condicao):
            for linha_bloco in bloco_entao:
                try:
                    self._executar_linha(linhas, linhas.index(linha_bloco))
                except AegisBreak:
                    raise
                except AegisContinue:
                    raise
        
        # Handle else
        if i < len(linhas) - 1 and linhas[i + 1].strip() == 'senao':
            i += 2  # Skip senao
            bloco_senao = []
            while i < len(linhas):
                l = linhas[i].strip()
                if l == '}':
                    break
                if l:
                    bloco_senao.append(l)
                i += 1
            
            if not self._to_bool(valor_condicao):
                for linha_bloco in bloco_senao:
                    self._executar_linha(linhas, linhas.index(linha_bloco))
        
        return i
    
    def _executar_while(self, linhas: List[str], indice: int) -> int:
        """Executa loop enquanto"""
        linha = linhas[indice]
        
        match = re.match(r'enquanto\s*\((.+)\)', linha)
        if not match:
            return indice
        
        condicao = match.group(1).strip()
        
        bloco = []
        i = indice + 1
        while i < len(linhas):
            l = linhas[i].strip()
            if l == '}':
                break
            if l:
                bloco.append((i, l))
            i += 1
        
        while self._to_bool(self._avaliar(condicao)):
            try:
                for idx, linha_bloco in bloco:
                    self._executar_linha(linhas, idx)
            except AegisBreak:
                break
            except AegisContinue:
                continue
        
        return i
    
    def _executar_for(self, linhas: List[str], indice: int) -> int:
        """Executa loop para"""
        linha = linhas[indice]
        
        # para (inicializacao; condicao; atualizacao)
        match = re.match(r'para\s*\((.+);(.+);(.+)\)', linha)
        if match:
            init = match.group(1).strip()
            cond = match.group(2).strip()
            incr = match.group(3).strip()
            
            # Execute initialization
            self._declarar_variavel(init) if '=' in init else None
            
            bloco = []
            i = indice + 1
            while i < len(linhas):
                l = linhas[i].strip()
                if l == '}':
                    break
                if l:
                    bloco.append((i, l))
                i += 1
            
            while self._to_bool(self._avaliar(cond)):
                try:
                    for idx, linha_bloco in bloco:
                        self._executar_linha(linhas, idx)
                except AegisBreak:
                    break
                except AegisContinue:
                    pass
                
                # Execute increment
                try:
                    self._avaliar(incr)
                except:
                    pass
            
            return i
        
        # paraCada (variavel : iteravel)
        match = re.match(r'para\s+(\w+)\s+em\s+(.+)', linha)
        if match:
            var_name = match.group(1).strip()
            iterable = self._avaliar(match.group(2).strip())
            
            bloco = []
            i = indice + 1
            while i < len(linhas):
                l = linhas[i].strip()
                if l == '}':
                    break
                if l:
                    bloco.append((i, l))
                i += 1
            
            for item in iterable:
                self.variaveis[var_name] = item
                try:
                    for idx, linha_bloco in bloco:
                        self._executar_linha(linhas, idx)
                except AegisBreak:
                    break
                except AegisContinue:
                    continue
            
            return i
        
        return indice
    
    def _executar_try(self, linhas: List[str], indice: int) -> int:
        """Executa bloco tentar-capturar"""
        bloco_tentar = []
        bloco_capturar = []
        bloco_finally = []
        
        i = indice + 1
        modo = 'tentar'
        
        while i < len(linhas):
            l = linhas[i].strip()
            
            if l == '}':
                i += 1
                continue
            if l.startswith('capturar'):
                modo = 'capturar'
                i += 1
                continue
            if l == 'finalmente':
                modo = 'finally'
                i += 1
                continue
            
            if modo == 'tentar':
                if l:
                    bloco_tentar.append((i, l))
            elif modo == 'capturar':
                if l:
                    bloco_capturar.append((i, l))
            elif modo == 'finally':
                if l:
                    bloco_finally.append((i, l))
            
            i += 1
        
        erro = None
        try:
            for idx, linha_bloco in bloco_tentar:
                self._executar_linha(linhas, idx)
        except Exception as e:
            erro = e
        
        if erro and bloco_capturar:
            self.variaveis['__erro__'] = str(erro)
            for idx, linha_bloco in bloco_capturar:
                self._executar_linha(linhas, idx)
        
        if bloco_finally:
            for idx, linha_bloco in bloco_finally:
                self._executar_linha(linhas, idx)
        
        return i
    
    def _definir_funcao(self, linhas: List[str], indice: int) -> int:
        """Define função"""
        linha = linhas[indice]
        
        # funcao nome(parametros) -> retorno { corpo }
        match = re.match(r'funcao\s+(\w+)\s*\((.*)\)(?:\s*->\s*\w+)?\s*\{', linha)
        if not match:
            return indice
        
        nome = match.group(1)
        params_str = match.group(2)
        
        params = [p.strip() for p in params_str.split(',') if p.strip()]
        
        corpo = []
        i = indice + 1
        while i < len(linhas):
            l = linhas[i].strip()
            if l == '}':
                break
            if l:
                corpo.append(l)
            i += 1
        
        def funcao_wrapper(args):
            escopo_anterior = dict(self.variaveis)
            self.variaveis.update(dict(zip(params, args)))
            
            try:
                for linha_corpo in corpo:
                    self._executar_linha(corpo, corpo.index(linha_corpo))
            except AegisReturn as e:
                resultado = e.valor
            except Exception as e:
                resultado = None
            
            self.variaveis = escopo_anterior
            return resultado
        
        self.funcoes[nome] = funcao_wrapper
        self.variaveis[nome] = funcao_wrapper
        
        return i
    
    def _executar_return(self, linha: str, indice: int) -> int:
        """Executa retorno"""
        if 'retornar' in linha:
            valor_str = linha.replace('retornar', '').strip()
            if valor_str:
                valor = self._avaliar(valor_str)
                raise AegisReturn(valor)
            raise AegisReturn(None)
        return indice
    
    def _avaliar(self, expr: str) -> Any:
        """Avalia expressão"""
        expr = expr.strip()
        
        if not expr:
            return None
        
        # String literal
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        # Boolean literals
        if expr == 'verdadeiro':
            return True
        if expr == 'falso':
            return False
        if expr == 'nulo':
            return None
        
        # Number
        try:
            if '.' in expr:
                return float(expr)
            return int(expr)
        except:
            pass
        
        # Variable
        if expr in self.variaveis:
            return self.variaveis[expr]
        
        # Function call
        if '(' in expr:
            return self._avaliar_funcao(expr)
        
        # Operators
        return self._avaliar_expressao(expr)
    
    def _avaliar_funcao(self, expr: str) -> Any:
        """Avalia chamada de função"""
        match = re.match(r'(\w+)\((.*)\)', expr)
        if not match:
            return None
        
        nome = match.group(1)
        args_str = match.group(2)
        
        args = []
        if args_str.strip():
            args = [self._avaliar(arg.strip()) for arg in self._parse_args(args_str)]
        
        if nome in self.funcoes:
            return self.funcoes[nome](args)
        
        return None
    
    def _avaliar_expressao(self, expr: str) -> Any:
        """Avalia expressão aritmética"""
        # Handle operators
        for op in ['+', '-', '*', '/', '%', '==', '!=', '>', '<', '>=', '<=']:
            if op in expr and op not in ['-', '+'] or expr.count(op) == 1 and op in ['-', '+']:
                parts = expr.split(op)
                if len(parts) == 2:
                    try:
                        a = self._avaliar(parts[0])
                        b = self._avaliar(parts[1])
                        
                        if op == '+':
                            if isinstance(a, str) or isinstance(b, str):
                                return str(a) + str(b)
                            return a + b
                        elif op == '-':
                            return a - b
                        elif op == '*':
                            return a * b
                        elif op == '/':
                            return a / b if b != 0 else 0
                        elif op == '%':
                            return a % b
                        elif op == '==':
                            return a == b
                        elif op == '!=':
                            return a != b
                        elif op == '>':
                            return a > b
                        elif op == '<':
                            return a < b
                        elif op == '>=':
                            return a >= b
                        elif op == '<=':
                            return a <= b
                    except:
                        pass
        
        # Addition with strings
        if '+' in expr:
            parts = expr.split('+')
            try:
                resultado = ''
                for p in parts:
                    p = p.strip()
                    if p in self.variaveis:
                        resultado += str(self.variaveis[p])
                    elif p.startswith('"') and p.endswith('"'):
                        resultado += p[1:-1]
                    else:
                        resultado += p
                return resultado
            except:
                pass
        
        return expr
    
    def _to_bool(self, valor: Any) -> bool:
        """Converte para booleano"""
        if valor is None:
            return False
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, (int, float)):
            return valor != 0
        if isinstance(valor, str):
            return valor != ''
        if isinstance(valor, (list, dict, tuple)):
            return len(valor) > 0
        return bool(valor)
    
    # Built-in functions
    def _print(self, args):
        print(*args)
        self.output.append(' '.join(str(a) for a in args))
    
    def _log(self, args):
        self.output.append(str(args[0]) if args else '')
    
    def _len(self, args):
        return len(args[0]) if args else 0
    
    def _type(self, args):
        return type(args[0]).__name__ if args else 'nulo'
    
    def _int(self, args):
        return int(args[0]) if args else 0
    
    def _float(self, args):
        return float(args[0]) if args else 0.0
    
    def _str(self, args):
        return str(args[0]) if args else ''
    
    def _bool(self, args):
        return bool(args[0]) if args else False
    
    def _list(self, args):
        return list(args[0]) if args else []
    
    def _dict(self, args):
        return dict(args[0]) if args else {}
    
    def _input(self, args):
        return input(args[0] if args else '')
    
    def _random(self, args):
        import random
        if len(args) >= 2:
            return random.randint(args[0], args[1])
        return random.randint(0, 100)
    
    def _sort(self, args):
        lista = args[0] if args else []
        lista.sort()
        return lista
    
    def _reverse(self, args):
        lista = args[0] if args else []
        lista.reverse()
        return lista
    
    def _abs(self, args):
        return abs(args[0]) if args else 0
    
    def _round(self, args):
        return round(args[0]) if args else 0
    
    def _max(self, args):
        return max(args[0]) if args else None
    
    def _min(self, args):
        return min(args[0]) if args else None
    
    def _sum(self, args):
        return sum(args[0]) if args else 0
    
    def _avg(self, args):
        lista = args[0] if args else []
        return sum(lista) / len(lista) if lista else 0


def executar(codigo: str) -> List[str]:
    """Executa código AegisX"""
    executor = Executor()
    return executor.executar(codigo)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            codigo = f.read()
        executar(codigo)
    else:
        print("Uso: python executor_avancado.py arquivo.agx")
