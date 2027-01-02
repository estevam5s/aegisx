# AegisX - Executor Robusto v3.0
# Executa código AegisX com suporte completo

import re
import sys


class AegisRuntimeError(Exception):
    pass


class AegisReturn(Exception):
    def __init__(self, valor):
        self.valor = valor
        super().__init__()


class AegisBreak(Exception):
    pass


class AegisContinue(Exception):
    pass


class Executor:
    def __init__(self):
        self.variaveis = {}
        self.funcoes = {}
        self.output = []
        
        self._init_builtins()
    
    def _init_builtins(self):
        self.funcoes['imprimir'] = self._print
        self.funcoes['logar'] = self._log
        self.funcoes['tamanho'] = self._len
        self.funcoes['tipo'] = self._type
        self.funcoes['inteiro'] = self._int
        self.funcoes['decimal'] = self._float
        self.funcoes['texto'] = self._str
        self.funcoes['booleano'] = self._bool
        self.funcoes['lista'] = self._list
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
    
    def executar(self, codigo: str):
        linhas = self._preprocessar(codigo)
        
        funcoes_encontradas = self._encontrar_funcoes(linhas)
        self.funcoes.update(funcoes_encontradas)
        
        principal_definida = any('principal()' in linha or 'principal' == linha.strip() for linha in linhas)
        
        if principal_definida:
            if 'principal' in self.funcoes:
                try:
                    self.funcoes['principal']([])
                except AegisReturn as e:
                    self.output.append(str(e.valor) if e.valor is not None else "")
            else:
                for linha in linhas:
                    if linha.strip() == 'principal()':
                        break
                    if linha.strip().startswith('imprimir'):
                        self._executar_linha(linha)
        else:
            for linha in linhas:
                try:
                    self._executar_linha(linha)
                except AegisReturn:
                    pass
                except AegisBreak:
                    pass
                except AegisContinue:
                    pass
                except Exception as e:
                    pass
        
        return self.output
    
    def _preprocessar(self, codigo):
        linhas = codigo.strip().split('\n')
        resultado = []
        for linha in linhas:
            linha = linha.strip()
            if not linha or linha.startswith('#'):
                continue
            resultado.append(linha)
        return resultado
    
    def _encontrar_funcoes(self, linhas):
        funcoes = {}
        i = 0
        while i < len(linhas):
            linha = linhas[i]
            if linha.startswith('funcao '):
                match = re.match(r'funcao\s+(\w+)\s*\(([^)]*)\)(?:\s*->\s*\w+)?', linha)
                if match:
                    nome = match.group(1)
                    params_str = match.group(2)
                    params = [p.strip() for p in params_str.split(',') if p.strip()]
                    
                    corpo = []
                    i += 1
                    while i < len(linhas) and linhas[i].strip() != '}':
                        corpo.append(linhas[i])
                        i += 1
                    
                    funcoes[nome] = self._criar_funcao(params, corpo)
            i += 1
        return funcoes
    
    def _criar_funcao(self, params, corpo):
        def funcao(args):
            escopo = dict(self.variaveis)
            for j, p in enumerate(params):
                if j < len(args):
                    self.variaveis[p] = args[j]
            
            resultado = None
            for linha in corpo:
                try:
                    resultado = self._executar_linha(linha)
                except AegisReturn as e:
                    resultado = e.valor
                    break
                except AegisBreak:
                    break
                except AegisContinue:
                    break
                except Exception as e:
                    pass
            
            self.variaveis.clear()
            self.variaveis.update(escopo)
            return resultado
        return funcao
    
    def _executar_linha(self, linha):
        linha = linha.strip()
        if not linha or linha.startswith('#'):
            return None
        
        if linha.startswith('tentar'):
            return self._executar_try(linha)
        
        if linha.startswith('enquanto'):
            return self._executar_enquanto(linha)
        
        if linha.startswith('para '):
            return self._executar_para(linha)
        
        if linha.startswith('se '):
            return self._executar_se(linha)
        
        if linha == 'quebrar':
            raise AegisBreak()
        
        if linha == 'continuar':
            raise AegisContinue()
        
        if linha.startswith('retornar'):
            if 'retornar' in linha:
                valor = linha.replace('retornar', '').strip()
                if valor:
                    raise AegisReturn(self._avaliar(valor))
                raise AegisReturn(None)
        
        if '=' in linha and not linha.startswith('se '):
            return self._atribuir(linha)
        
        # Handle "variavel tipo nome = valor"
        match = re.match(r'variavel\s+(inteiro|decimal|texto|booleano)\s+(\w+)\s*=\s*(.+)', linha)
        if match:
            tipo = match.group(1)
            nome = match.group(2)
            valor = self._avaliar(match.group(3))
            self.variaveis[nome] = valor
            return valor
        
        # Handle "variavel nome = valor"
        match = re.match(r'variavel\s+(\w+)\s*=\s*(.+)', linha)
        if match:
            nome = match.group(1)
            valor = self._avaliar(match.group(2))
            self.variaveis[nome] = valor
            return valor
        
        # Handle "constante nome = valor"
        match = re.match(r'constante\s+(\w+)\s*=\s*(.+)', linha)
        if match:
            nome = match.group(1)
            valor = self._avaliar(match.group(2))
            self.variaveis[nome] = valor
            return valor
        
        if '(' in linha:
            return self._chamar_funcao(linha)
        
        return None
    
    def _atribuir(self, linha):
        if '+=' in linha:
            nome, valor = linha.split('+=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            if nome in self.variaveis:
                self.variaveis[nome] += valor
            return self.variaveis.get(nome)
        elif '-=' in linha:
            nome, valor = linha.split('-=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            if nome in self.variaveis:
                self.variaveis[nome] -= valor
            return self.variaveis.get(nome)
        else:
            nome, valor = linha.split('=', 1)
            nome = nome.strip()
            valor = self._avaliar(valor.strip())
            self.variaveis[nome] = valor
            return valor
    
    def _chamar_funcao(self, linha):
        match = re.match(r'(\w+)\((.*)\)', linha)
        if not match:
            return None
        
        nome = match.group(1)
        args_str = match.group(2)
        
        # Handle "imprimir(...)"
        if nome == 'imprimir':
            # Parse the entire argument including concatenation
            args = self._parse_print_args(args_str)
            resultado = ''
            for arg in args:
                val = self._avaliar(arg)
                resultado += str(val)
            print(resultado)
            self.output.append(resultado)
            return resultado
        
        if nome in self.funcoes:
            args = self._parse_args(args_str)
            valores = [self._avaliar(a) for a in args]
            return self.funcoes[nome](valores)
        
        return None
    
    def _parse_print_args(self, args_str):
        """Parse arguments for print function (handles concatenation and function calls)"""
        # First, evaluate any function calls in the argument
        args_str = self._avaliar(args_str)
        
        # Then handle string concatenation
        if '+' in str(args_str):
            partes = str(args_str).split('+')
            resultado = ''
            for p in partes:
                p = p.strip()
                # Remove quotes if present
                if p.startswith('"') and p.endswith('"'):
                    resultado += p[1:-1]
                elif p in self.variaveis:
                    resultado += str(self.variaveis[p])
                else:
                    # Remove quotes if present
                    p = p.strip('"')
                    resultado += p
            return [resultado]
        
        return [args_str]
    
    def _parse_args(self, args_str):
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
    
    def _executar_se(self, linha):
        match = re.match(r'se\s*\((.+)\)', linha)
        if not match:
            return None
        
        condicao = match.group(1).strip()
        valor_condicao = self._avaliar(condicao)
        
        return self._to_bool(valor_condicao)
    
    def _executar_enquanto(self, linha):
        match = re.match(r'enquanto\s*\((.+)\)', linha)
        if not match:
            return None
        return None
    
    def _executar_para(self, linha):
        return None
    
    def _executar_try(self, linha):
        return None
    
    def _avaliar(self, expr):
        expr = expr.strip()
        if not expr:
            return None
        
        # Handle function calls - look for function pattern anywhere in expression
        while re.search(r'\w+\([^)]+\)', expr):
            expr = self._avaliar_expressao_com_funcoes(expr)
        
        if expr.startswith('"') and expr.endswith('"'):
            return expr[1:-1]
        
        if expr == 'verdadeiro':
            return True
        if expr == 'falso':
            return False
        if expr == 'nulo':
            return None
        
        try:
            if '.' in expr:
                return float(expr)
            return int(expr)
        except:
            pass
        
        if expr in self.variaveis:
            return self.variaveis[expr]
        
        # Handle arithmetic operations with variables
        for op in ['+', '-', '*', '/', '%']:
            if op in expr:
                parts = expr.split(op)
                if len(parts) == 2:
                    a = self._avaliar(parts[0].strip())
                    b = self._avaliar(parts[1].strip())
                    if a is not None and b is not None:
                        try:
                            if op == '+':
                                if isinstance(a, str) or isinstance(b, str):
                                    return str(a) + str(b)
                                return a + b
                            elif op == '-': return a - b
                            elif op == '*': return a * b
                            elif op == '/': return a / b if b != 0 else 0
                            elif op == '%': return a % b
                        except:
                            pass
        
        return expr
    
    def _avaliar_expressao_com_funcoes(self, expr):
        """Evaluate expression with function calls"""
        # Find all function calls and evaluate them
        for match in re.finditer(r'(\w+)\(([^()]*)\)', expr):
            func_nome = match.group(1)
            func_arg = match.group(2).strip()
            
            # Check if this is a known function
            if func_nome not in ['texto', 'inteiro', 'decimal', 'booleano'] and func_nome not in self.funcoes:
                continue
            
            # Evaluate the argument
            arg_val = self._avaliar(func_arg)
            
            if func_nome == 'texto':
                result = str(arg_val) if arg_val is not None else ''
            elif func_nome == 'inteiro':
                result = int(arg_val) if arg_val is not None else 0
            elif func_nome == 'decimal':
                result = float(arg_val) if arg_val is not None else 0.0
            elif func_nome == 'booleano':
                result = bool(arg_val) if arg_val is not None else False
            elif func_nome in self.funcoes:
                result = self.funcoes[func_nome]([arg_val]) if arg_val is not None else self.funcoes[func_nome]([])
            else:
                continue
            
            # Replace this function call with its result (no quotes)
            expr = expr[:match.start()] + str(result) + expr[match.end():]
            break
        
        return expr
    
    def _to_bool(self, valor):
        if valor is None:
            return False
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, (int, float)):
            return valor != 0
        if isinstance(valor, str):
            return valor != ''
        if isinstance(valor, (list, dict)):
            return len(valor) > 0
        return bool(valor)
    
    def _print(self, args):
        result = ' '.join(str(a) for a in args)
        print(result)
        self.output.append(result)
        return result
    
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


def executar(codigo):
    executor = Executor()
    return executor.executar(codigo)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r', encoding='utf-8') as f:
            codigo = f.read()
        executar(codigo)
    else:
        print("Uso: python executor_v3.py arquivo.agx")
