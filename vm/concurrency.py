"""
AegisX Concurrency - Threading, Locks, Channels, and More
Sistema de concorrência para a VM AegisX
"""

import threading
import queue
import asyncio
from typing import Any, Optional, List, Callable, Dict
from dataclasses import dataclass, field
from enum import Enum
from concurrent.futures import ThreadPoolExecutor, Future
import time
import weakref


class ThreadState(Enum):
    """Estado de uma thread"""
    NEW = "nova"
    RUNNING = "executando"
    WAITING = "esperando"
    TERMINATED = "terminada"
    CANCELLED = "cancelada"


@dataclass
class ThreadInfo:
    """Informações sobre uma thread"""
    thread_id: int
    nome: str
    estado: ThreadState = ThreadState.NEW
    funcao: Optional[Callable] = None
    argumentos: tuple = field(default_factory=tuple)
    resultado: Any = None
    erro: Optional[Exception] = None


class Thread:
    """
    Thread wrapper para AegisX
    """
    
    _thread_counter = 0
    _threads: Dict[int, 'Thread'] = {}
    
    def __init__(self, funcao: Callable, nome: Optional[str] = None,
                 args: tuple = (), kwargs: dict = None):
        Thread._thread_counter += 1
        self.thread_id = Thread._thread_counter
        
        if nome is None:
            nome = f"Thread-{self.thread_id}"
        
        self.nome = nome
        self.funcao = funcao
        self.args = args
        self.kwargs = kwargs or {}
        
        self._thread: Optional[threading.Thread] = None
        self._result: Any = None
        self._exception: Optional[Exception] = None
        self._state = ThreadState.NEW
        
        Thread._threads[self.thread_id] = self
    
    def iniciar(self) -> 'Thread':
        """Inicia a thread"""
        self._state = ThreadState.RUNNING
        self._thread = threading.Thread(
            target=self._run,
            name=self.nome,
            args=self.args,
            kwargs=self.kwargs
        )
        self._thread.start()
        return self
    
    def _run(self):
        """Executa a função da thread"""
        try:
            self._result = self.funcao(*self.args, **self.kwargs)
        except Exception as e:
            self._exception = e
        finally:
            self._state = ThreadState.TERMINATED
    
    def join(self, timeout: Optional[float] = None):
        """Aguarda a thread terminar"""
        if self._thread:
            self._thread.join(timeout)
    
    def get_result(self) -> Any:
        """Obtém resultado da thread"""
        if self._exception:
            raise self._exception
        return self._result
    
    def is_alive(self) -> bool:
        """Verifica se thread está viva"""
        return self._thread.is_alive() if self._thread else False
    
    def get_state(self) -> ThreadState:
        """Obtém estado da thread"""
        return self._state
    
    @staticmethod
    def get_current_thread_id() -> int:
        """Obtém ID da thread atual"""
        return threading.get_ident()
    
    @staticmethod
    def list_threads() -> List['Thread']:
        """Lista todas as threads"""
        return list(Thread._threads.values())


class Mutex:
    """
    Mutex (Mutual Exclusion) para sincronização
    """
    
    def __init__(self, nome: str = ""):
        self.nome = nome
        self._lock = threading.Lock()
        self._owner: Optional[int] = None
        self._count = 0
    
    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        """Adquire o lock"""
        if timeout < 0:
            result = self._lock.acquire(blocking)
        else:
            result = self._lock.acquire(blocking, timeout)
        
        if result:
            self._owner = threading.get_ident()
            self._count += 1
        
        return result
    
    def release(self):
        """Libera o lock"""
        if self._owner == threading.get_ident():
            self._count -= 1
            if self._count == 0:
                self._owner = None
            self._lock.release()
    
    def try_acquire(self) -> bool:
        """Tenta adquirir sem bloquear"""
        return self.acquire(blocking=False)
    
    def is_locked(self) -> bool:
        """Verifica se está bloqueado"""
        return self._lock.locked()
    
    def __enter__(self):
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
        return False


class Semaphore:
    """
    Semáforo para controle de acesso concorrente
    """
    
    def __init__(self, valor_inicial: int = 1, nome: str = ""):
        self.nome = nome
        self._semaphore = threading.Semaphore(valor_inicial)
    
    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        """Adquire o semáforo"""
        if timeout < 0:
            return self._semaphore.acquire(blocking)
        else:
            return self._semaphore.acquire(blocking, timeout)
    
    def release(self):
        """Libera o semáforo"""
        self._semaphore.release()
    
    def get_value(self) -> int:
        """Obtém valor atual"""
        return self._semaphore._value
    
    def __enter__(self):
        self.acquire()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
        return False


class Event:
    """
    Evento para sincronização entre threads
    """
    
    def __init__(self, nome: str = ""):
        self.nome = nome
        self._event = threading.Event()
    
    def set(self):
        """Sinaliza o evento"""
        self._event.set()
    
    def clear(self):
        """Limpa o evento"""
        self._event.clear()
    
    def is_set(self) -> bool:
        """Verifica se está setado"""
        return self._event.is_set()
    
    def wait(self, timeout: Optional[float] = None) -> bool:
        """Espera pelo evento"""
        return self._event.wait(timeout)


class Condition:
    """
    Condição para sincronização mais complexa
    """
    
    def __init__(self, mutex: Optional[Mutex] = None):
        self._mutex = mutex or Mutex()
        self._condition = threading.Condition(self._mutex._lock)
    
    def wait(self, timeout: Optional[float] = None) -> bool:
        """Espera pela condição"""
        return self._condition.wait(timeout)
    
    def notify(self, n: int = 1):
        """Notifica uma thread"""
        self._condition.notify(n)
    
    def notify_all(self):
        """Notifica todas as threads"""
        self._condition.notify_all()
    
    def acquire(self):
        """Adquire o lock"""
        self._mutex.acquire()
    
    def release(self):
        """Libera o lock"""
        self._mutex.release()


class Channel:
    """
    Canal de comunicação entre threads (like Go channels)
    """
    
    def __init__(self, tamanho_buffer: int = 0, nome: str = ""):
        self.nome = nome
        self._queue: queue.Queue = queue.Queue(maxsize=tamanho_buffer)
        self._closed = False
    
    def send(self, valor: Any, timeout: Optional[float] = None) -> bool:
        """Envia valor para o canal"""
        if self._closed:
            raise RuntimeError("Canal fechado")
        
        try:
            self._queue.put(valor, block=True, timeout=timeout)
            return True
        except queue.Full:
            return False
    
    def receive(self, timeout: Optional[float] = None) -> Any:
        """Recebe valor do canal"""
        if self._closed and self._queue.empty():
            raise StopIteration("Canal fechado")
        
        try:
            return self._queue.get(block=True, timeout=timeout)
        except queue.Empty:
            return None
    
    def close(self):
        """Fecha o canal"""
        self._closed = True
    
    def is_closed(self) -> bool:
        """Verifica se canal está fechado"""
        return self._closed
    
    def is_empty(self) -> bool:
        """Verifica se canal está vazio"""
        return self._queue.empty()
    
    def is_full(self) -> bool:
        """Verifica se canal está cheio"""
        return self._queue.full()
    
    def size(self) -> int:
        """Tamanho atual do canal"""
        return self._queue.qsize()


class ReadWriteLock:
    """
    Lock de leitura/escrita (Multiple readers, single writer)
    """
    
    def __init__(self):
        self._read_ready = threading.Condition(threading.Lock())
        self._readers = 0
        self._writers_waiting = 0
        self._writer_active = False
    
    def acquire_read(self):
        """Adquire lock de leitura"""
        with self._read_ready:
            while self._writer_active or self._writers_waiting > 0:
                self._read_ready.wait()
            self._readers += 1
    
    def release_read(self):
        """Libera lock de leitura"""
        with self._read_ready:
            self._readers -= 1
            if self._readers == 0:
                self._read_ready.notify_all()
    
    def acquire_write(self):
        """Adquire lock de escrita"""
        with self._read_ready:
            self._writers_waiting += 1
            while self._readers > 0 or self._writer_active:
                self._read_ready.wait()
            self._writers_waiting -= 1
            self._writer_active = True
    
    def release_write(self):
        """Libera lock de escrita"""
        with self._read_ready:
            self._writer_active = False
            self._read_ready.notify_all()
    
    def read_lock(self):
        """Context manager para leitura"""
        return _ReadLockContext(self)
    
    def write_lock(self):
        """Context manager para escrita"""
        return _WriteLockContext(self)


class _ReadLockContext:
    def __init__(self, rwlock: ReadWriteLock):
        self._rwlock = rwlock
    
    def __enter__(self):
        self._rwlock.acquire_read()
        return self
    
    def __exit__(self, *args):
        self._rwlock.release_read()


class _WriteLockContext:
    def __init__(self, rwlock: ReadWriteLock):
        self._rwlock = rwlock
    
    def __enter__(self):
        self._rwlock.acquire_write()
        return self
    
    def __exit__(self, *args):
        self._rwlock.release_write()


class ThreadPool:
    """
    Pool de threads para execução de tarefas
    """
    
    def __init__(self, max_workers: int = 4):
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._futures: List[Future] = []
    
    def submit(self, funcao: Callable, *args, **kwargs) -> Future:
        """Submete tarefa para execução"""
        future = self._executor.submit(funcao, *args, **kwargs)
        self._futures.append(future)
        return future
    
    def map(self, funcao: Callable, *iterables):
        """Executa função para cada elemento"""
        return self._executor.map(funcao, *iterables)
    
    def shutdown(self, wait: bool = True):
        """Desliga o pool"""
        self._executor.shutdown(wait)
    
    def __enter__(self):
        return self
    
    def __exit__(self, *args):
        self.shutdown()


# Factory functions
def thread_criar(funcao: Callable, nome: str = "", 
                 args: tuple = ()) -> Thread:
    """Cria uma nova thread"""
    return Thread(funcao, nome, args)


def thread_iniciar(thread: Thread) -> Thread:
    """Inicia uma thread"""
    return thread.iniciar()


def mutex_criar(nome: str = "") -> Mutex:
    """Cria um novo mutex"""
    return Mutex(nome)


def semaphore_criar(valor: int = 1, nome: str = "") -> Semaphore:
    """Cria um novo semáforo"""
    return Semaphore(valor, nome)


def evento_criar(nome: str = "") -> Event:
    """Cria um novo evento"""
    return Event(nome)


def canal_criar(tamanho: int = 0, nome: str = "") -> Channel:
    """Cria um novo canal"""
    return Channel(tamanho, nome)


def pool_criar(max_workers: int = 4) -> ThreadPool:
    """Cria um pool de threads"""
    return ThreadPool(max_workers)


if __name__ == '__main__':
    print("=== Teste de Concorrência ===")
    
    mutex = mutex_criar("teste")
    mutex.acquire()
    print("Mutex adquirido")
    mutex.release()
    print("Mutex liberado")
    
    canal = canal_criar(2)
    canal.send("mensagem1")
    canal.send("mensagem2")
    print(f"Canal tamanho: {canal.size()}")
    
    msg = canal.receive()
    print(f"Mensagem recebida: {msg}")
    
    def tarefa(x):
        return x * 2
    
    with pool_criar(2) as pool:
        future = pool.submit(tarefa, 5)
        print(f"Resultado: {future.result()}")
    
    print("\nTeste de thread:")
    def contar(n):
        for i in range(n):
            print(f"Contando: {i}")
            time.sleep(0.1)
    
    t = thread_criar(contar, "Contador", (5,))
    thread_iniciar(t)
    t.join()
    print("Thread terminada")
