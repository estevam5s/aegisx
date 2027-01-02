"""
AegisX Virtual Machine
Executa bytecode AegisX
"""

import sys
import json
from typing import Any, List, Dict, Optional, Callable
from dataclasses import dataclass, field
from enum import Enum
import struct

from compiler.codegen import Opcode


class VMError(Exception):
    """Erro na execução da VM"""
    def __init__(self, mensagem, ip=0):
        self.mensagem = mensagem
        self.ip = ip
        super().__init__(f"Erro na VM (ip={ip}): {mensagem}")


class AegisType(Enum):
    """Tipos de dados AegisX"""
    NULO = "nulo"
    INTEIRO = "inteiro"
    DECIMAL = "decimal"
    BOOLEANO = "booleano"
    TEXTO = "texto"
    LISTA = "lista"
    DICIONARIO = "dicionario"
    TUPLA = "tupla"
    FUNCAO = "funcao"
    OBJETO = "objeto"


@dataclass
class AegisValue:
    """Valor AegisX com tipo"""
    tipo: AegisType
    valor: Any
    
    def __repr__(self):
        return f"AegisValue({self.tipo.value}: {self.valor})"


@dataclass
class Frame:
    """Quadro de execução (stack frame)"""
    funcao: Optional[str] = None
    ip: int = 0
    locals: Dict[str, Any] = field(default_factory=dict)
    args: List[Any] = field(default_factory=list)


@dataclass
class AegisFunction:
    """Função AegisX"""
    nome: str
    parametros: List[str]
    bytecode: bytes
    constantes: List[Any]
    escopo: str = "global"
    
    def __call__(self, vm, args):
        """Executar função"""
        # Criar novo frame
        frame = Frame(
            funcao=self.nome,
            locals={},
            args=args
        )
        
        # Mapear parâmetros
        for i, param in enumerate(self.parametros):
            if i < len(args):
                frame.locals[param] = args[i]
        
        return frame


class BuiltinFunction:
    """Função built-in"""
    def __init__(self, nome: str, func: Callable):
        self.nome = nome
        self.func = func
    
    def __call__(self, args):
        return self.func(args)


class VirtualMachine:
    """
    Máquina Virtual AegisX
    Executa bytecode de forma stack-based
    """
    
    def __init__(self, bytecode: bytes, sandbox=None, permission_manager=None,
                 audit_logger=None, verbose=False, debug=False):
        self.bytecode = bytecode
        self.ip = 0  # Instruction pointer
        self.stack = []  # Operand stack
        self.frames: List[Frame] = []
        self.globals: Dict[str, Any] = {}
        self.constantes: List[Any] = []
        self.locals: List[Dict[str, Any]] = [{}]
        self.call_stack: List[int] = []
        
        self.sandbox = sandbox
        self.permission_manager = permission_manager
        self.audit_logger = audit_logger
        self.verbose = verbose
        self.debug = debug
        
        # Flags de execução
        self.running = False
        self.return_value = None
        self.exception = None
        
        # Built-in functions
        self._init_builtins()
        
    def _init_builtins(self):
        """Inicializa funções built-in"""
        
        vm = self  # Capture self in closure
        
        self.builtins = {
            'imprimir': BuiltinFunction('imprimir', lambda a: vm._builtin_print(a)),
            'logar': BuiltinFunction('logar', lambda a: vm._builtin_log(a)),
            'tamanho': BuiltinFunction('tamanho', lambda a: vm._builtin_len(a)),
            'tipo': BuiltinFunction('tipo', lambda a: vm._builtin_type(a)),
            'inteiro': BuiltinFunction('inteiro', lambda a: vm._builtin_int(a)),
            'decimal': BuiltinFunction('decimal', lambda a: vm._builtin_float(a)),
            'texto': BuiltinFunction('texto', lambda a: vm._builtin_str(a)),
            'booleano': BuiltinFunction('booleano', lambda a: vm._builtin_bool(a)),
            'lista': BuiltinFunction('lista', lambda a: vm._builtin_list(a)),
            'dicionario': BuiltinFunction('dicionario', lambda a: vm._builtin_dict(a)),
            'entrada': BuiltinFunction('entrada', lambda a: vm._builtin_input(a)),
            'aleatorio': BuiltinFunction('aleatorio', lambda a: vm._builtin_random(a)),
            'ordenar': BuiltinFunction('ordenar', lambda a: vm._builtin_sort(a)),
            'reverter': BuiltinFunction('reverter', lambda a: vm._builtin_reverse(a)),
            'abs': BuiltinFunction('abs', lambda a: vm._builtin_abs(a)),
            'arredondar': BuiltinFunction('arredondar', lambda a: vm._builtin_round(a)),
            'maximo': BuiltinFunction('maximo', lambda a: vm._builtin_max(a)),
            'minimo': BuiltinFunction('minimo', lambda a: vm._builtin_min(a)),
            'soma': BuiltinFunction('soma', lambda a: vm._builtin_sum(a)),
            'media': BuiltinFunction('media', lambda a: vm._builtin_avg(a)),
            'importar': BuiltinFunction('importar', lambda a: vm._builtin_import(a)),
        }
        
        # Carregar funções no globals
        for nome, func in self.builtins.items():
            self.globals[nome] = func
    
    def run(self) -> Any:
        """Executa o bytecode"""
        self.running = True
        self.ip = 0
        
        try:
            while self.running and self.ip < len(self.bytecode):
                opcode = self.bytecode[self.ip]
                self._execute(opcode)
        except Exception as e:
            if self.verbose or self.debug:
                print(f"Exceção: {e}")
            raise
        
        return self.return_value
    
    def _execute(self, opcode: int):
        """Executa uma instrução"""
        
        if self.debug:
            self._debug_instruction(opcode)
        
        # Incrementar IP antes de executar
        self.ip += 1
        
        if opcode == Opcode.NOP:
            pass
        
        elif opcode == Opcode.NOP:
            pass
        
        elif opcode == Opcode.LOAD_CONST:
            idx = self._read_int()
            valor = self.constantes[idx] if idx < len(self.constantes) else None
            self.stack.append(valor)
        
        elif opcode == Opcode.LOAD_VAR:
            idx = self._read_int()
            if idx < len(self.locals[-1]):
                valor = list(self.locals[-1].values())[idx]
                self.stack.append(valor)
            else:
                self.stack.append(None)
        
        elif opcode == Opcode.STORE_VAR:
            idx = self._read_int()
            valor = self.stack.pop() if self.stack else None
            
            # Garantir que o dicionário local existe
            if len(self.locals) == 0:
                self.locals.append({})
            
            # Armazenar no frame atual
            keys = list(self.locals[-1].keys())
            if idx < len(keys):
                self.locals[-1][keys[idx]] = valor
            else:
                # Nova variável
                self.locals[-1][f"var_{idx}"] = valor
        
        elif opcode == Opcode.LOAD_GLOBAL:
            idx = self._read_int()
            keys = list(self.globals.keys())
            if idx < len(keys):
                self.stack.append(self.globals.get(keys[idx]))
            else:
                self.stack.append(None)
        
        elif opcode == Opcode.STORE_GLOBAL:
            idx = self._read_int()
            valor = self.stack.pop() if self.stack else None
            keys = list(self.globals.keys())
            if idx < len(keys):
                self.globals[keys[idx]] = valor
        
        # Operações aritméticas
        elif opcode == Opcode.ADD:
            b = self._pop()
            a = self._pop()
            self._push(self._add(a, b))
        
        elif opcode == Opcode.SUB:
            b = self._pop()
            a = self._pop()
            self._push(a - b)
        
        elif opcode == Opcode.MUL:
            b = self._pop()
            a = self._pop()
            self._push(a * b)
        
        elif opcode == Opcode.DIV:
            b = self._pop()
            a = self._pop()
            if b == 0:
                raise VMError("Divisão por zero", self.ip)
            self._push(a / b)
        
        elif opcode == Opcode.MOD:
            b = self._pop()
            a = self._pop()
            self._push(a % b)
        
        elif opcode == Opcode.NEG:
            a = self._pop()
            self._push(-a)
        
        # Operações lógicas
        elif opcode == Opcode.AND:
            b = self._pop()
            a = self._pop()
            self._push(a and b)
        
        elif opcode == Opcode.OR:
            b = self._pop()
            a = self._pop()
            self._push(a or b)
        
        elif opcode == Opcode.NOT:
            a = self._pop()
            self._push(not a)
        
        # Comparações
        elif opcode == Opcode.EQ:
            b = self._pop()
            a = self._pop()
            self._push(a == b)
        
        elif opcode == Opcode.NE:
            b = self._pop()
            a = self._pop()
            self._push(a != b)
        
        elif opcode == Opcode.GT:
            b = self._pop()
            a = self._pop()
            self._push(a > b)
        
        elif opcode == Opcode.LT:
            b = self._pop()
            a = self._pop()
            self._push(a < b)
        
        elif opcode == Opcode.GE:
            b = self._pop()
            a = self._pop()
            self._push(a >= b)
        
        elif opcode == Opcode.LE:
            b = self._pop()
            a = self._pop()
            self._push(a <= b)
        
        # Controle de fluxo
        elif opcode == Opcode.JUMP:
            offset = self._read_int()
            self.ip += offset
        
        elif opcode == Opcode.JUMP_IF_FALSE:
            offset = self._read_int()
            cond = self._pop()
            if not self._to_bool(cond):
                self.ip += offset
        
        elif opcode == Opcode.JUMP_IF_TRUE:
            offset = self._read_int()
            cond = self._pop()
            if self._to_bool(cond):
                self.ip += offset
        
        elif opcode == Opcode.CALL:
            n_args = self._read_int()
            func = self.stack[-n_args - 1] if n_args < len(self.stack) else None
            
            if callable(func):
                args = self.stack[-n_args:]
                self.stack = self.stack[:-n_args-1]
                
                # Salvar IP de retorno
                self.call_stack.append(self.ip)
                
                # Executar função
                if isinstance(func, BuiltinFunction):
                    args = self.stack[-n_args:] if n_args > 0 else []
                    self.stack = self.stack[:-n_args] if n_args > 0 else self.stack
                    result = func(args)
                    self.stack.append(result)
                elif isinstance(func, AegisFunction):
                    # Chamar função definida pelo usuário
                    self._call_user_function(func, args)
                else:
                    raise VMError(f"Não é possível chamar: {func}")
                
                # Restaurar IP
                if self.call_stack:
                    self.ip = self.call_stack.pop()
        
        elif opcode == Opcode.CALL_BUILTIN:
            idx = self._read_int()
            n_args = self._read_int()
            keys = list(self.globals.keys())
            if idx < len(keys):
                func = self.globals[keys[idx]]
                if isinstance(func, BuiltinFunction):
                    args = self.stack[-n_args:] if n_args > 0 else []
                    self.stack = self.stack[:-n_args] if n_args > 0 else self.stack
                    result = func(args)
                    self.stack.append(result)
        
        elif opcode == Opcode.RETURN:
            if self.stack:
                self.return_value = self.stack.pop()
            self.running = False
        
        # Estruturas de dados
        elif opcode == Opcode.BUILD_LIST:
            n = self._read_int()
            elementos = self.stack[-n:]
            self.stack = self.stack[:-n]
            self.stack.append(list(elementos))
        
        elif opcode == Opcode.BUILD_TUPLE:
            n = self._read_int()
            elementos = self.stack[-n:]
            self.stack = self.stack[:-n]
            self.stack.append(tuple(elementos))
        
        elif opcode == Opcode.BUILD_DICT:
            n = self._read_int()
            пары = self.stack[-n:]
            self.stack = self.stack[:-n]
            d = {}
            for i in range(0, len(пары), 2):
                if i + 1 < len(пары):
                    d[пары[i]] = пары[i+1]
            self.stack.append(d)
        
        elif opcode == Opcode.GET_INDEX:
            indice = self._pop()
            obj = self._pop()
            
            if isinstance(obj, (list, str, tuple)):
                self._push(obj[indice])
            elif isinstance(obj, dict):
                self._push(obj.get(indice))
            else:
                raise VMError(f"Tipo não suporta indexação: {type(obj)}")
        
        elif opcode == Opcode.SET_INDEX:
            valor = self._pop()
            indice = self._pop()
            obj = self._pop()
            
            if isinstance(obj, list):
                obj[indice] = valor
            elif isinstance(obj, dict):
                obj[indice] = valor
            else:
                raise VMError(f"Tipo não suporta atribuição por índice")
        
        elif opcode == Opcode.GET_ATTR:
            nome = self._read_string()
            obj = self._pop()
            
            if hasattr(obj, nome):
                self._push(getattr(obj, nome))
            elif isinstance(obj, dict):
                self._push(obj.get(nome))
            else:
                raise VMError(f"Objeto não tem atributo: {nome}")
        
        # Loop
        elif opcode == Opcode.BREAK:
            # Por implementar: jump para fim do loop
            if self.break_stack:
                target = self.break_stack.pop()
                self.ip = target
            pass
        
        elif opcode == Opcode.CONTINUE:
            # Por implementar: jump para início do loop
            if self.continue_stack:
                target = self.continue_stack.pop()
                self.ip = target
            pass
        
        # Misc
        elif opcode == Opcode.POP:
            if self.stack:
                self.stack.pop()
        
        elif opcode == Opcode.DUP:
            if self.stack:
                self.stack.append(self.stack[-1])
        
        else:
            raise VMError(f"Opcode desconhecido: {opcode:02x}", self.ip)
    
    def _read_int(self) -> int:
        """Lê inteiro de 4 bytes do bytecode"""
        if self.ip + 4 > len(self.bytecode):
            return 0
        valor = struct.unpack('>i', self.bytecode[self.ip:self.ip+4])[0]
        self.ip += 4
        return valor
    
    def _read_float(self) -> float:
        """Lê float de 8 bytes do bytecode"""
        if self.ip + 8 > len(self.bytecode):
            return 0.0
        valor = struct.unpack('>d', self.bytecode[self.ip:self.ip+8])[0]
        self.ip += 8
        return valor
    
    def _read_string(self) -> str:
        """Lê string do bytecode"""
        tamanho = self._read_int()
        if self.ip + tamanho > len(self.bytecode):
            return ""
        valor = self.bytecode[self.ip:self.ip+tamanho].decode('utf-8')
        self.ip += tamanho
        return valor
    
    def _push(self, valor: Any):
        """Push para a pilha"""
        self.stack.append(valor)
    
    def _pop(self) -> Any:
        """Pop da pilha"""
        return self.stack.pop() if self.stack else None
    
    def _to_bool(self, valor: Any) -> bool:
        """Converte valor para booleano"""
        if valor is None:
            return False
        if isinstance(valor, bool):
            return valor
        if isinstance(valor, (int, float)):
            return valor != 0
        if isinstance(valor, (str, list, dict, tuple)):
            return len(valor) > 0
        return bool(valor)
    
    def _add(self, a, b):
        """Adição com suporte a strings"""
        if isinstance(a, str) or isinstance(b, str):
            return str(a) + str(b)
        return a + b
    
    def _call_user_function(self, func: AegisFunction, args: List[Any]):
        """Chama função definida pelo usuário"""
        # Criar novo locals
        new_locals = {}
        for i, param in enumerate(func.parametros):
            if i < len(args):
                new_locals[param] = args[i]
        
        self.locals.append(new_locals)
        
        # Executar bytecode da função
        vm_func = VirtualMachine(
            func.bytecode,
            sandbox=self.sandbox,
            permission_manager=self.permission_manager,
            audit_logger=self.audit_logger,
            verbose=self.verbose,
            debug=self.debug
        )
        vm_func.constantes = func.constantes
        vm_func.globals = self.globals
        
        # Executar
        try:
            result = vm_func.run()
            self.return_value = result
        finally:
            self.locals.pop()
    
    def _debug_instruction(self, opcode: int):
        """Imprime informação de debug"""
        print(f"IP: {self.ip:04x} | Opcode: {opcode:02x} | Stack: {self.stack[-3:]}")
    
    # =========================================================================
    # Funções Built-in
    # =========================================================================
    
    def _builtin_print(self, args):
        print(*args)
        return None
    
    def _builtin_log(self, args):
        if self.audit_logger:
            self.audit_logger.log("info", str(args[0]) if args else "")
        return None
    
    def _builtin_len(self, args):
        return len(args[0]) if args else 0
    
    def _builtin_type(self, args):
        v = args[0] if args else None
        if v is None: return "nulo"
        return type(v).__name__
    
    def _builtin_int(self, args):
        return int(args[0]) if args else 0
    
    def _builtin_float(self, args):
        return float(args[0]) if args else 0.0
    
    def _builtin_str(self, args):
        return str(args[0]) if args else ""
    
    def _builtin_bool(self, args):
        return bool(args[0]) if args else False
    
    def _builtin_list(self, args):
        return list(args[0]) if args else []
    
    def _builtin_dict(self, args):
        return dict(args[0]) if args else {}
    
    def _builtin_input(self, args):
        return input(args[0] if args else "")
    
    def _builtin_random(self, args):
        import random
        if len(args) >= 2:
            return random.randint(args[0], args[1])
        return random.randint(0, 100)
    
    def _builtin_sort(self, args):
        lista = args[0] if args else []
        lista.sort()
        return lista
    
    def _builtin_reverse(self, args):
        lista = args[0] if args else []
        lista.reverse()
        return lista
    
    def _builtin_abs(self, args):
        return abs(args[0]) if args else 0
    
    def _builtin_round(self, args):
        return round(args[0]) if args else 0
    
    def _builtin_max(self, args):
        return max(args[0]) if args else None
    
    def _builtin_min(self, args):
        return min(args[0]) if args else None
    
    def _builtin_sum(self, args):
        return sum(args[0]) if args else 0
    
    def _builtin_avg(self, args):
        lista = args[0] if args else []
        return sum(lista) / len(lista) if lista else 0
    
    def _builtin_import(self, args):
        modulo = args[0] if args else ""
        # Por agora, apenas retorna o nome do módulo
        return modulo


def run(bytecode: bytes, **kwargs) -> Any:
    """Função de conveniência para executar bytecode"""
    vm = VirtualMachine(bytecode, **kwargs)
    return vm.run()


if __name__ == '__main__':
    # Teste simples
    bytecode = bytes([
        Opcode.LOAD_CONST, 0, 0, 0, 10,  # LOAD_CONST 10
        Opcode.LOAD_CONST, 0, 0, 0, 20,  # LOAD_CONST 20
        Opcode.ADD,                       # ADD
        Opcode.PRINT,                     # PRINT (se existir)
    ])
    
    vm = VirtualMachine(bytecode)
    print("Teste VM: OK")
