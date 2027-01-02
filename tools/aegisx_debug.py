"""
AegisX Debugger - Ferramenta de Debug Interativo
Debugger estilo PDB para código AegisX
"""

import sys
import os
import traceback
import readline
from typing import Any, Optional, List, Dict, Callable, Set
from dataclasses import dataclass, field
from enum import Enum
import code


class DebugState(Enum):
    """Estado do debugger"""
    IDLE = "idle"
    RUNNING = "running"
    BREAKPOINT = "breakpoint"
    STEPPING = "stepping"
    FINISHED = "finished"
    ERROR = "error"


@dataclass
class Breakpoint:
    """Breakpoint"""
    id: int
    arquivo: str
    linha: int
    condicao: Optional[str] = None
    habilitado: bool = True
    hits: int = 0
    
    def should_break(self, line: int, vars: Dict[str, Any] = None) -> bool:
        """Verifica se deve parar neste breakpoint"""
        if not self.habilitado or line != self.linha:
            return False
        
        if self.condicao and vars:
            try:
                return eval(self.condicao, {}, vars)
            except:
                return True
        
        return True


@dataclass
class StackFrame:
    """Quadro de stack"""
    funcao: str
    arquivo: str
    linha: int
    locals: Dict[str, Any] = field(default_factory=dict)
    globals: Dict[str, Any] = field(default_factory=dict)


class Debugger:
    """
    Debugger interativo para AegisX
    """
    
    _breakpoint_counter = 0
    
    def __init__(self, verbose: bool = True):
        self.state = DebugState.IDLE
        self.verbose = verbose
        
        self.breakpoints: Dict[int, Breakpoint] = {}
        self.breakpoints_by_file: Dict[str, List[Breakpoint]] = {}
        
        self.current_file: Optional[str] = None
        self.current_line: int = 0
        
        self.stack: List[StackFrame] = []
        self.call_stack: List[int] = []
        
        self.variables: Dict[str, Any] = {}
        self.globals: Dict[str, Any] = {}
        
        self.step_mode = False
        self.quitting = False
        
        self._commands = self._init_commands()
    
    def _init_commands(self) -> Dict[str, Callable]:
        """Inicializa comandos do debugger"""
        return {
            'help': self.cmd_help,
            'h': self.cmd_help,
            'break': self.cmd_break,
            'b': self.cmd_break,
            'clear': self.cmd_clear,
            'c': self.cmd_continue,
            'continue': self.cmd_continue,
            'step': self.cmd_step,
            's': self.cmd_step,
            'next': self.cmd_next,
            'n': self.cmd_next,
            'run': self.cmd_run,
            'r': self.cmd_run,
            'quit': self.cmd_quit,
            'q': self.cmd_quit,
            'print': self.cmd_print,
            'p': self.cmd_print,
            'list': self.cmd_list,
            'l': self.cmd_list,
            'locals': self.cmd_locals,
            'globals': self.cmd_globals,
            'stack': self.cmd_stack,
            'where': self.cmd_stack,
            'w': self.cmd_stack,
            'up': self.cmd_up,
            'down': self.cmd_down,
            'enable': self.cmd_enable,
            'disable': self.cmd_disable,
            'condition': self.cmd_condition,
            'ignore': self.cmd_ignore,
            'info': self.cmd_info,
            'i': self.cmd_info,
        }
    
    def set_breakpoint(self, arquivo: str, linha: int, 
                       condicao: Optional[str] = None) -> int:
        """Define um breakpoint"""
        Debugger._breakpoint_counter += 1
        bp = Breakpoint(
            id=Debugger._breakpoint_counter,
            arquivo=arquivo,
            linha=linha,
            condicao=condicao
        )
        
        self.breakpoints[bp.id] = bp
        
        if arquivo not in self.breakpoints_by_file:
            self.breakpoints_by_file[arquivo] = []
        self.breakpoints_by_file[arquivo].append(bp)
        
        if self.verbose:
            print(f"Breakpoint {bp.id} definido em {arquivo}:{linha}")
        
        return bp.id
    
    def clear_breakpoint(self, bp_id: int):
        """Remove um breakpoint"""
        if bp_id in self.breakpoints:
            bp = self.breakpoints[bp_id]
            del self.breakpoints[bp_id]
            
            if bp.arquivo in self.breakpoints_by_file:
                self.breakpoints_by_file[bp.arquivo] = [
                    b for b in self.breakpoints_by_file[bp.arquivo] 
                    if b.id != bp_id
                ]
            
            if self.verbose:
                print(f"Breakpoint {bp_id} removido")
    
    def check_breakpoint(self, arquivo: str, linha: int) -> bool:
        """Verifica se deve parar em breakpoint"""
        if arquivo in self.breakpoints_by_file:
            for bp in self.breakpoints_by_file[arquivo]:
                if bp.should_break(linha, self.variables):
                    bp.hits += 1
                    return True
        return False
    
    def set_source_info(self, arquivo: str, linha: int):
        """Define informações de origem atuais"""
        self.current_file = arquivo
        self.current_line = linha
    
    def add_stack_frame(self, funcao: str, arquivo: str, linha: int,
                       locals_dict: Dict[str, Any] = None,
                       globals_dict: Dict[str, Any] = None):
        """Adiciona frame ao stack"""
        frame = StackFrame(
            funcao=funcao,
            arquivo=arquivo,
            linha=linha,
            locals=locals_dict or {},
            globals=globals_dict or {}
        )
        self.stack.append(frame)
    
    def pop_stack_frame(self):
        """Remove frame do stack"""
        if self.stack:
            self.stack.pop()
    
    def update_variables(self, vars_dict: Dict[str, Any]):
        """Atualiza variáveis locais"""
        self.variables.update(vars_dict)
    
    def start(self, arquivo: str):
        """Inicia debugging"""
        self.current_file = arquivo
        self.state = DebugState.RUNNING
        
        if self.verbose:
            print(f"Iniciando debug de: {arquivo}")
            print("Digite 'help' para comandos disponíveis")
    
    def stop(self):
        """Para debugging"""
        self.state = DebugState.FINISHED
        self.quitting = True
    
    def interact(self):
        """Modo interativo"""
        while not self.quitting and self.state != DebugState.FINISHED:
            try:
                if self.step_mode:
                    self.cmd_list([])
                
                prompt = f"(AegisX) "
                cmd = input(prompt).strip()
                
                if not cmd:
                    continue
                
                parts = cmd.split(None, 1)
                command = parts[0]
                args = parts[1].split() if len(parts) > 1 else []
                
                if command in self._commands:
                    self._commands[command](args)
                else:
                    print(f"Comando desconhecido: {command}")
                    print("Digite 'help' para ajuda")
                    
            except KeyboardInterrupt:
                print("\nInterrupção. Digite 'q' para sair.")
            except EOFError:
                break
            except Exception as e:
                print(f"Erro: {e}")
                traceback.print_exc()
    
    # =========================================================================
    # Comandos do Debugger
    # =========================================================================
    
    def cmd_help(self, args: List[str]):
        """Mostra ajuda"""
        help_text = """
Comandos disponíveis:

  run (r)           - Reinicia o programa
  continue (c)      - Continua execução até próximo breakpoint
  step (s)          - Executa próxima linha (entra em funções)
  next (n)          - Executa próxima linha ( pula funções)
  quit (q)          - Sai do debugger
  
  break (b)         - Define breakpoint
  clear             - Remove breakpoint
  disable           - Desabilita breakpoint
  enable            - Habilita breakpoint
  condition         - Define condição para breakpoint
  
  print (p)         - Mostra valor de variável
  list (l)          - Lista código fonte
  locals            - Mostra variáveis locais
  globals           - Shows variáveis globais
  stack (w)         - Mostra stack trace
  up/down           - Move entre frames
  
  info (i)          - Mostra informações
  help (h)          - Esta ajuda
"""
        print(help_text)
    
    def cmd_break(self, args: List[str]):
        """Define breakpoint"""
        if not args:
            print("Uso: break [arquivo:]linha [condição]")
            return
        
        location = args[0]
        condicao = args[1] if len(args) > 1 else None
        
        if ':' in location:
            arquivo, linha = location.rsplit(':', 1)
        else:
            arquivo = self.current_file
            linha = location
        
        try:
            linha = int(linha)
            self.set_breakpoint(arquivo, linha, condicao)
        except ValueError:
            print(f"Linha inválida: {linha}")
    
    def cmd_clear(self, args: List[str]):
        """Remove breakpoint"""
        if not args:
            print("Uso: clear <id>")
            return
        
        try:
            bp_id = int(args[0])
            self.clear_breakpoint(bp_id)
        except ValueError:
            print(f"ID inválido: {args[0]}")
    
    def cmd_continue(self, args: List[str]):
        """Continua execução"""
        self.step_mode = False
        self.state = DebugState.RUNNING
        print("Continuando execução...")
    
    def cmd_step(self, args: List[str]):
        """Step into"""
        self.step_mode = True
        self.state = DebugState.STEPPING
        print("Stepping (entrando em funções)...")
    
    def cmd_next(self, args: List[str]):
        """Next (step over)"""
        self.step_mode = True
        self.state = DebugState.STEPPING
        print("Next (pulando funções)...")
    
    def cmd_run(self, args: List[str]):
        """Reinicia programa"""
        self.state = DebugState.RUNNING
        self.stack.clear()
        print("Reiniciando programa...")
    
    def cmd_quit(self, args: List[str]):
        """Sai do debugger"""
        self.quitting = True
        self.state = DebugState.FINISHED
        print("Saindo do debugger...")
    
    def cmd_print(self, args: List[str]):
        """Mostra valor de variável"""
        if not args:
            print("Uso: print <variável>")
            return
        
        var_name = args[0]
        
        if var_name in self.variables:
            print(f"{var_name} = {self.variables[var_name]}")
        elif var_name in self.globals:
            print(f"{var_name} = {self.globals[var_name]}")
        else:
            print(f"Variável '{var_name}' não encontrada")
    
    def cmd_list(self, args: List[str]):
        """Lista código fonte"""
        if not self.current_file or not os.path.exists(self.current_file):
            print(f"Arquivo não encontrado: {self.current_file}")
            return
        
        try:
            with open(self.current_file, 'r') as f:
                lines = f.readlines()
            
            start = max(0, self.current_line - 5)
            end = min(len(lines), self.current_line + 5)
            
            for i in range(start, end):
                marker = ">>>" if i + 1 == self.current_line else "   "
                print(f"{marker} {i+1:4d}: {lines[i].rstrip()}")
                
        except Exception as e:
            print(f"Erro ao listar: {e}")
    
    def cmd_locals(self, args: List[str]):
        """Mostra variáveis locais"""
        if not self.stack:
            print("Sem stack frames")
            return
        
        frame = self.stack[-1]
        print(f"Variáveis locais em {frame.funcao}:")
        for name, value in frame.locals.items():
            print(f"  {name} = {value}")
    
    def cmd_globals(self, args: List[str]):
        """Mostra variáveis globais"""
        print("Variáveis globais:")
        for name, value in self.globals.items():
            print(f"  {name} = {value}")
    
    def cmd_stack(self, args: List[str]):
        """Mostra stack trace"""
        if not self.stack:
            print("Stack vazio")
            return
        
        print("Stack trace:")
        for i, frame in enumerate(self.stack):
            marker = "->" if i == len(self.stack) - 1 else "  "
            print(f"{marker} {i}: {frame.funcao} em {frame.arquivo}:{frame.linha}")
    
    def cmd_up(self, args: List[str]):
        """Move para cima no stack"""
        if self.stack:
            self.stack.pop()
    
    def cmd_down(self, args: List[str]):
        """Move para baixo no stack"""
        pass
    
    def cmd_enable(self, args: List[str]):
        """Habilita breakpoint"""
        if args:
            try:
                bp_id = int(args[0])
                if bp_id in self.breakpoints:
                    self.breakpoints[bp_id].habilitado = True
                    print(f"Breakpoint {bp_id} habilitado")
            except ValueError:
                pass
    
    def cmd_disable(self, args: List[str]):
        """Desabilita breakpoint"""
        if args:
            try:
                bp_id = int(args[0])
                if bp_id in self.breakpoints:
                    self.breakpoints[bp_id].habilitado = False
                    print(f"Breakpoint {bp_id} desabilitado")
            except ValueError:
                pass
    
    def cmd_condition(self, args: List[str]):
        """Define condição para breakpoint"""
        if len(args) < 2:
            print("Usage: condition <id> <condição>")
            return
        
        try:
            bp_id = int(args[0])
            condicao = ' '.join(args[1:])
            
            if bp_id in self.breakpoints:
                self.breakpoints[bp_id].condicao = condicao
                print(f"Condição definida para breakpoint {bp_id}")
        except ValueError:
            pass
    
    def cmd_ignore(self, args: List[str]):
        """Ignora breakpoint N vezes"""
        pass
    
    def cmd_info(self, args: List[str]):
        """Mostra informações"""
        if not args:
            print("Uso: info <break|program|stack>")
            return
        
        if args[0] == 'break':
            print("Breakpoints:")
            for bp in self.breakpoints.values():
                status = "habilitado" if bp.habilitado else "desabilitado"
                print(f"  {bp.id}: {bp.arquivo}:{bp.linha} ({status})")
        elif args[0] == 'program':
            print(f"Arquivo: {self.current_file}")
            print(f"Linha: {self.current_line}")
            print(f"Estado: {self.state.value}")


# Função principal para iniciar debugger
def debug_file(arquivo: str, args: List[str] = None):
    """Inicia debugging de um arquivo"""
    if not os.path.exists(arquivo):
        print(f"Arquivo não encontrado: {arquivo}")
        return 1
    
    debugger = Debugger(verbose=True)
    debugger.start(arquivo)
    
    if args:
        for arg in args:
            if ':' in arg:
                arquivo_bp, linha = arg.rsplit(':', 1)
                try:
                    debugger.set_breakpoint(arquivo_bp, int(linha))
                except ValueError:
                    pass
    
    try:
        from executor import executar
        executar(arquivo)
    except Exception as e:
        print(f"Erro durante execução: {e}")
        traceback.print_exc()
        debugger.state = DebugState.ERROR
    
    return 0


if __name__ == '__main__':
    if len(sys.argv) > 1:
        debug_file(sys.argv[1], sys.argv[2:])
    else:
        print("Uso: python -m debugger <arquivo.agx> [breakpoints]")
