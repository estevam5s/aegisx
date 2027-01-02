"""
AegisX Import Resolver - Sistema de Módulos Avançado
Resolve e carrega módulos AegisX
"""

import os
import sys
import importlib.util
import json
from typing import Any, Optional, List, Dict, Set, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import hashlib


@dataclass
class ModuleInfo:
    """Informações sobre um módulo"""
    nome: str
    caminho: str
    bytecode: Optional[bytes] = None
    codigo_fonte: Optional[str] = None
    simbolos: Dict[str, Any] = field(default_factory=dict)
    dependencias: List[str] = field(default_factory=list)
    carregado: bool = False
    cacheado: bool = False


class ModuleCache:
    """Cache de módulos carregados"""
    
    def __init__(self):
        self._cache: Dict[str, ModuleInfo] = {}
        self._search_paths: List[str] = []
    
    def add(self, module: ModuleInfo):
        """Adiciona módulo ao cache"""
        self._cache[module.nome] = module
        module.cacheado = True
    
    def get(self, nome: str) -> Optional[ModuleInfo]:
        """Obtém módulo do cache"""
        return self._cache.get(nome)
    
    def has(self, nome: str) -> bool:
        """Verifica se módulo está cacheado"""
        return nome in self._cache
    
    def remove(self, nome: str):
        """Remove módulo do cache"""
        if nome in self._cache:
            del self._cache[nome]
    
    def clear(self):
        """Limpa o cache"""
        self._cache.clear()
    
    def add_search_path(self, path: str):
        """Adiciona caminho de busca"""
        if path not in self._search_paths:
            self._search_paths.append(path)
    
    def get_search_paths(self) -> List[str]:
        """Obtém caminhos de busca"""
        return self._search_paths.copy()


class ImportResolver:
    """
    Resolvedor de imports para AegisX
    """
    
    def __init__(self, search_paths: Optional[List[str]] = None):
        self.cache = ModuleCache()
        
        if search_paths:
            for path in search_paths:
                self.cache.add_search_path(path)
        else:
            self._init_default_paths()
        
        self._loaded_modules: Set[str] = set()
        self._loading_modules: Set[str] = set()
    
    def _init_default_paths(self):
        """Inicializa caminhos de busca padrão"""
        stdlib_path = os.path.join(os.path.dirname(__file__), '..', 'stdlib')
        if os.path.exists(stdlib_path):
            self.cache.add_search_path(stdlib_path)
        
        current_dir = os.getcwd()
        self.cache.add_search_path(current_dir)
        
        if 'AEGISX_PATH' in os.environ:
            for path in os.environ['AEGISX_PATH'].split(os.pathsep):
                self.cache.add_search_path(path)
    
    def resolve_module(self, module_name: str) -> Optional[str]:
        """
        Resolve o caminho de um módulo pelo nome
        Retorna o caminho completo ou None se não encontrado
        """
        if module_name in self._loaded_modules:
            cached = self.cache.get(module_name)
            return cached.caminho if cached else None
        
        extensions = ['.agx', '.agxc', '.py']
        
        for search_path in self.cache.get_search_paths():
            for ext in extensions:
                module_path = os.path.join(search_path, module_name.replace('.', os.sep) + ext)
                if os.path.exists(module_path):
                    return module_path
                
                module_dir = os.path.join(search_path, module_name.replace('.', os.sep))
                if os.path.isdir(module_dir):
                    for init_file in ['__init__.agx', '__init__.agxc', '__init__.py']:
                        init_path = os.path.join(module_dir, init_file)
                        if os.path.exists(init_path):
                            return init_path
        
        return None
    
    def load_module(self, module_name: str, path: str) -> ModuleInfo:
        """
        Carrega um módulo do disco
        """
        if module_name in self._loading_modules:
            raise ImportError(f"Ciclo de import detectado: {module_name}")
        
        self._loading_modules.add(module_name)
        
        try:
            if path.endswith('.py'):
                return self._load_python_module(module_name, path)
            else:
                return self._load_aegisx_module(module_name, path)
        finally:
            self._loading_modules.discard(module_name)
    
    def _load_aegisx_module(self, module_name: str, path: str) -> ModuleInfo:
        """Carrega módulo AegisX"""
        with open(path, 'r', encoding='utf-8') as f:
            source_code = f.read()
        
        bytecode = self._compile_module(source_code)
        
        module = ModuleInfo(
            nome=module_name,
            caminho=path,
            codigo_fonte=source_code,
            bytecode=bytecode,
            carregado=True
        )
        
        self.cache.add(module)
        self._loaded_modules.add(module_name)
        
        return module
    
    def _load_python_module(self, module_name: str, path: str) -> ModuleInfo:
        """Carrega módulo Python como fallback"""
        module = ModuleInfo(
            nome=module_name,
            caminho=path,
            carregado=True
        )
        
        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec and spec.loader:
            module_obj = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module_obj
            spec.loader.exec_module(module_obj)
            
            module.simbolos = {
                name: getattr(module_obj, name) 
                for name in dir(module_obj) 
                if not name.startswith('_')
            }
        
        self.cache.add(module)
        self._loaded_modules.add(module_name)
        
        return module
    
    def _compile_module(self, source_code: str) -> Optional[bytes]:
        """Compila código fonte para bytecode"""
        try:
            from compiler.lexer import tokenize
            from compiler.parser import parse
            from compiler.semantic import analyze
            from compiler.codegen import generate
            
            tokens = tokenize(source_code)
            ast = parse(tokens)
            ast = analyze(ast)
            bytecode = generate(ast)
            
            return bytecode
        except Exception as e:
            print(f"Erro compilando módulo: {e}")
            return None
    
    def import_module(self, module_name: str, 
                     alias: Optional[str] = None,
                     items: Optional[List[str]] = None) -> ModuleInfo:
        """
        Importa um módulo
        """
        if self.cache.has(module_name):
            cached = self.cache.get(module_name)
            if cached:
                return cached
        
        path = self.resolve_module(module_name)
        if not path:
            raise ImportError(f"Módulo '{module_name}' não encontrado")
        
        module = self.load_module(module_name, path)
        
        if alias:
            self.cache.add(ModuleInfo(
                nome=alias,
                caminho=module.caminho,
                bytecode=module.bytecode,
                codigo_fonte=module.codigo_fonte,
                simbolos=module.simbolos,
                carregado=True,
                cacheado=True
            ))
        
        return module
    
    def import_from(self, module_name: str, items: List[str]) -> Dict[str, Any]:
        """
        Importa itens específicos de um módulo
        Ex: de "modulo" importar { item1, item2 }
        """
        module = self.import_module(module_name)
        
        result = {}
        for item in items:
            if item in module.simbolos:
                result[item] = module.simbolos[item]
            else:
                raise ImportError(f"Símbolo '{item}' não encontrado em '{module_name}'")
        
        return result
    
    def reload_module(self, module_name: str) -> ModuleInfo:
        """Recarrega um módulo"""
        self.cache.remove(module_name)
        self._loaded_modules.discard(module_name)
        return self.import_module(module_name)
    
    def get_loaded_modules(self) -> Set[str]:
        """Retorna conjunto de módulos carregados"""
        return self._loaded_modules.copy()
    
    def add_search_path(self, path: str):
        """Adiciona caminho de busca"""
        self.cache.add_search_path(path)


# Instância global do resolvedor
_global_resolver: Optional[ImportResolver] = None


def get_resolver() -> ImportResolver:
    """Obtém o resolvedor global"""
    global _global_resolver
    if _global_resolver is None:
        _global_resolver = ImportResolver()
    return _global_resolver


def set_resolver(resolver: ImportResolver):
    """Define o resolvedor global"""
    global _global_resolver
    _global_resolver = resolver


# Funções built-in para a VM
def builtin_import(args: List[Any]) -> Any:
    """Função built-in importar()"""
    if not args:
        raise ValueError("importar() requer nome do módulo")
    
    module_name = args[0]
    resolver = get_resolver()
    
    try:
        module = resolver.import_module(module_name)
        return module.simbolos if module.simbolos else module.nome
    except ImportError as e:
        raise ImportError(f"Erro ao importar '{module_name}': {e}")


def builtin_require(args: List[Any]) -> Any:
    """Função require com cache"""
    if not args:
        raise ValueError("require() requer nome do módulo")
    
    module_name = args[0]
    resolver = get_resolver()
    
    if resolver.cache.has(module_name):
        return resolver.cache.get(module_name)
    
    return resolver.import_module(module_name)


if __name__ == '__main__':
    print("=== Teste do Import Resolver ===")
    
    resolver = ImportResolver()
    
    print(f"Caminhos de busca: {resolver.cache.get_search_paths()}")
    
    resolver.cache.add_search_path(os.path.join(os.path.dirname(__file__), '..', 'stdlib'))
    
    print(f"Resolvendo módulo 'crypto'...")
    path = resolver.resolve_module('crypto')
    print(f"Caminho encontrado: {path}")
    
    try:
        module = resolver.import_module('crypto')
        print(f"Módulo carregado: {module.nome}")
        print(f"Símbolos: {list(module.simbolos.keys())[:5]}...")
    except ImportError as e:
        print(f"Erro: {e}")
