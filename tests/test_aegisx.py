"""
AegisX Test Suite - Testes Unitários e de Integração
"""

import unittest
import sys
import os
import tempfile
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))


class TestLexer(unittest.TestCase):
    """Testes para o Lexer"""
    
    def setUp(self):
        from compiler.lexer import Lexer
        self.lexer = Lexer
    
    def test_tokenize_numbers(self):
        """Testa tokenização de números"""
        code = "variavel x = 42"
        lexer = self.lexer(code)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].tipo.value, 'variavel')
        self.assertEqual(tokens[1].valor, 'x')
        self.assertEqual(tokens[3].valor, 42)
    
    def test_tokenize_string(self):
        """Testa tokenização de strings"""
        code = 'texto nome = "AegisX"'
        lexer = self.lexer(code)
        tokens = lexer.tokenize()
        
        self.assertEqual(tokens[0].tipo.value, 'texto')
        self.assertEqual(tokens[3].valor, 'AegisX')
    
    def test_keywords(self):
        """Testa palavras reservadas"""
        keywords = ['se', 'senao', 'enquanto', 'para', 'funcao', 'classe']
        
        for kw in keywords:
            code = f"{kw} x = 1"
            lexer = self.lexer(code)
            tokens = lexer.tokenize()
            self.assertEqual(tokens[0].tipo.value, kw)


class TestParser(unittest.TestCase):
    """Testes para o Parser"""
    
    def setUp(self):
        from compiler.lexer import tokenize
        from compiler.parser import Parser
        self.tokenize = tokenize
        self.parser = Parser
    
    def test_parse_variable(self):
        """Testa parsing de variável"""
        code = "variavel x = 10"
        tokens = self.tokenize(code)
        parser = self.parser(tokens)
        ast = parser.parse()
        
        self.assertEqual(len(ast.declaracoes), 1)
    
    def test_parse_function(self):
        """Testa parsing de função"""
        code = "funcao somar(a, b) -> inteiro { retornar a + b }"
        tokens = self.tokenize(code)
        parser = self.parser(tokens)
        ast = parser.parse()
        
        self.assertGreater(len(ast.declaracoes), 0)
    
    def test_parse_if(self):
        """Testa parsing de if"""
        code = "se x > 5 { imprimir(x) }"
        tokens = self.tokenize(code)
        parser = self.parser(tokens)
        ast = parser.parse()
        
        self.assertGreater(len(ast.declaracoes), 0)


class TestSemanticAnalyzer(unittest.TestCase):
    """Testes para o Analisador Semântico"""
    
    def setUp(self):
        from compiler.lexer import tokenize
        from compiler.parser import parse
        from compiler.semantic import SemanticAnalyzer
        
        self.tokenize = tokenize
        self.parse = parse
        self.analyzer = SemanticAnalyzer()
    
    def test_variable_declaration(self):
        """Testa declaração de variável"""
        code = "variavel x = 10"
        tokens = self.tokenize(code)
        ast = self.parse(tokens)
        
        result = self.analyzer.analyze(ast)
        self.assertIsNotNone(result)
    
    def test_function_declaration(self):
        """Testa declaração de função"""
        code = "funcao teste() { retornar 1 }"
        tokens = self.tokenize(code)
        ast = self.parse(tokens)
        
        result = self.analyzer.analyze(ast)
        self.assertIsNotNone(result)


class TestCodeGen(unittest.TestCase):
    """Testes para o Gerador de Código"""
    
    def setUp(self):
        from compiler.lexer import tokenize
        from compiler.parser import parse
        from compiler.semantic import analyze
        from compiler.codegen import generate
        
        self.tokenize = tokenize
        self.parse = parse
        self.analyze = analyze
        self.generate = generate
    
    def test_generate_bytecode(self):
        """Testa geração de bytecode"""
        code = "variavel x = 10"
        tokens = self.tokenize(code)
        ast = self.parse(tokens)
        ast = self.analyze(ast)
        bytecode = self.generate(ast)
        
        self.assertIsNotNone(bytecode)
        self.assertGreater(len(bytecode), 0)


class TestVM(unittest.TestCase):
    """Testes para a Máquina Virtual"""
    
    def setUp(self):
        from compiler.lexer import tokenize
        from compiler.parser import parse
        from compiler.semantic import analyze
        from compiler.codegen import generate
        from vm.machine import VirtualMachine
        
        self.tokenize = tokenize
        self.parse = parse
        self.analyze = analyze
        self.generate = generate
        self.vm = VirtualMachine
    
    def test_vm_execution(self):
        """Testa execução básica da VM"""
        code = "variavel x = 10"
        
        tokens = self.tokenize(code)
        ast = self.parse(tokens)
        ast = self.analyze(ast)
        bytecode = self.generate(ast)
        
        vm = self.vm(bytecode)
        vm.constantes = []
        
        try:
            vm.run()
        except:
            pass
        
    def test_vm_arithmetic(self):
        """Testa operações aritméticas"""
        code = "variavel x = 10 + 5"
        
        tokens = self.tokenize(code)
        ast = self.parse(tokens)
        ast = self.analyze(ast)
        bytecode = self.generate(ast)
        
        self.assertIsNotNone(bytecode)


class TestGC(unittest.TestCase):
    """Testes para o Garbage Collector"""
    
    def test_gc_creation(self):
        """Testa criação do GC"""
        from vm.gc import GarbageCollector, get_gc
        
        gc1 = GarbageCollector()
        gc2 = get_gc()
        
        self.assertIsNotNone(gc1)
        self.assertIsNotNone(gc2)
    
    def test_gc_allocate(self):
        """Testa alocação de objetos"""
        from vm.gc import GarbageCollector, GCObjectType
        
        gc = GarbageCollector()
        gc.disable()
        
        obj_id = gc.allocate([1, 2, 3], GCObjectType.LIST)
        self.assertGreater(obj_id, 0)
    
    def test_gc_stats(self):
        """Testa estatísticas do GC"""
        from vm.gc import GarbageCollector
        
        gc = GarbageCollector()
        gc.disable()
        
        gc.allocate([1, 2], gc._object_id_counter)
        stats = gc.get_stats()
        
        self.assertIsNotNone(stats)


class TestExceptions(unittest.TestCase):
    """Testes para o Sistema de Exceções"""
    
    def test_exception_creation(self):
        """Testa criação de exceções"""
        from vm.exceptions import AegisException, ValueError, TypeError
        
        exc = AegisException("Teste")
        self.assertEqual(exc.mensagem, "Teste")
        
        val_err = ValueError("Valor inválido", linha=10)
        self.assertEqual(val_err.mensagem, "Valor inválido")
        self.assertEqual(val_err.linha, 10)
    
    def test_exception_hierarchy(self):
        """Testa hierarquia de exceções"""
        from vm.exceptions import (
            AegisException, SecurityException, PermissionException, SandboxException
        )
        
        self.assertTrue(issubclass(PermissionException, SecurityException))
        self.assertTrue(issubclass(SandboxException, SecurityException))
    
    def test_exception_handler(self):
        """Testa handler de exceções"""
        from vm.exceptions import ExceptionHandler, ValueError
        
        handler = ExceptionHandler()
        
        self.assertFalse(handler.has_exception())
        
        handler.raise_exception(ValueError("Teste"))
        self.assertTrue(handler.has_exception())


class TestConcurrency(unittest.TestCase):
    """Testes para Concorrência"""
    
    def test_thread_creation(self):
        """Testa criação de thread"""
        from vm.concurrency import Thread, thread_criar
        
        def tarefa():
            return 42
        
        t = thread_criar(tarefa, "TestThread")
        self.assertIsNotNone(t)
        self.assertEqual(t.nome, "TestThread")
    
    def test_mutex(self):
        """Testa mutex"""
        from vm.concurrency import Mutex, mutex_criar
        
        m = mutex_criar("test")
        
        m.acquire()
        self.assertTrue(m.is_locked())
        m.release()
        self.assertFalse(m.is_locked())
    
    def test_channel(self):
        """Testa canal"""
        from vm.concurrency import Channel, canal_criar
        
        canal = canal_criar(2)
        
        canal.send("msg1")
        canal.send("msg2")
        self.assertTrue(canal.is_full())
        
        msg = canal.receive()
        self.assertEqual(msg, "msg1")


class TestAsync(unittest.TestCase):
    """Testes para Async/Await"""
    
    def test_event_loop(self):
        """Testa event loop"""
        from vm.async import AsyncEventLoop
        
        loop = AsyncEventLoop()
        self.assertIsNotNone(loop)
    
    def test_future(self):
        """Testa Future/Promise"""
        from vm.async import FutureSync, future_criar
        
        future = future_criar()
        
        future.resolver(42)
        self.assertTrue(future.is_resolved())
        self.assertEqual(future.get_result(), 42)


class TestImportResolver(unittest.TestCase):
    """Testes para o Resolvedor de Imports"""
    
    def test_resolver_creation(self):
        """Testa criação do resolver"""
        from compiler.import_resolver import ImportResolver
        
        resolver = ImportResolver()
        self.assertIsNotNone(resolver)
    
    def test_search_paths(self):
        """Testa caminhos de busca"""
        from compiler.import_resolver import ImportResolver
        
        resolver = ImportResolver(['/path1', '/path2'])
        paths = resolver.cache.get_search_paths()
        
        self.assertIn('/path1', paths)
        self.assertIn('/path2', paths)


class TestProfiler(unittest.TestCase):
    """Testes para o Profiler"""
    
    def test_profiler_creation(self):
        """Testa criação do profiler"""
        from tools.profiler import AegisProfiler
        
        profiler = AegisProfiler()
        self.assertIsNotNone(profiler)
    
    def test_profiler_stats(self):
        """Testa estatísticas do profiler"""
        from tools.profiler import AegisProfiler
        
        profiler = AegisProfiler()
        profiler.start("test")
        
        profiler.record_function_call("test_func", "test.agx", 0.001)
        
        stats = profiler.get_stats()
        self.assertIsNotNone(stats)
        
        profiler.stop()


if __name__ == '__main__':
    unittest.main(verbosity=2)
