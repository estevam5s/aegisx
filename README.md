<div align="center">

<img src="docs/marca/logo.svg" alt="Logo: AegisX" width="120" />

# AegisX: linguagem para cibersegurança ética

**Lexer, parser, bytecode, máquina virtual com sandbox, depurador e bibliotecas de segurança, do zero em Python.**

Linguagem de propósito geral voltada a estudos de segurança autorizados. Tem compilador, máquina virtual, coleta de lixo, concorrência, depurador, profiler e biblioteca padrão próprios.

🔗 **Exemplos:** [exemplos/](exemplos/) · **Documentação:** [docs/](docs/)

> 🤝 **Vai continuar o projeto (você ou outro agente/dev)?** Use as bibliotecas de segurança só em sistemas seus ou com autorização por escrito. O sandbox da máquina virtual não substitui o isolamento do sistema operacional.

<br/>

![Python 3](https://img.shields.io/badge/Python_3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Versão 2.0](https://img.shields.io/badge/Vers%C3%A3o_2.0-0C1512?style=for-the-badge&logoColor=white)
![Bytecode e VM](https://img.shields.io/badge/Bytecode_e_VM-37E08B?style=for-the-badge&logoColor=black)

</div>

---

## 📑 Sumário

1. [O que é](#-o-que-é)
2. [É um SaaS ou Micro-SaaS?](#-é-um-saas-ou-micro-saas)
3. [Visão geral em números](#-visão-geral-em-números)
4. [Introdução](#-introdução)
5. [Instalação](#-instalação)
6. [Uso Básico](#-uso-básico)
7. [Novos Recursos v2.0](#-novos-recursos-v20)
8. [Sintaxe](#-sintaxe)
9. [Bibliotecas](#-bibliotecas)
10. [Projetos](#-projetos)
11. [Segurança](#-segurança)
12. [Ferramentas](#-ferramentas)
13. [Testes](#-testes)
14. [Exemplos](#-exemplos)
15. [Arquitetura](#-arquitetura)
16. [Contribuição](#-contribuição)
17. [Perguntas frequentes](#-perguntas-frequentes)
18. [Licença](#-licença)

---

## 🎯 O que é

AegisX: linguagem de programação para cibersegurança ética, feita do zero em Python 3, com compilador (lexer, parser, análise semântica e bytecode), máquina virtual com sandbox, concorrência, depurador, profiler e bibliotecas de segurança.

---

## 🏷 É um SaaS ou Micro-SaaS?

Projeto técnico e educacional. Não é um serviço.

---

## 📊 Visão geral em números

| Item | Quantidade |
|---|---|
| Arquivos no repositório | 117 |
| Linhas de código | 14.889 |
| Linguagens principais | Python |

Contagem de 25/12/2026, sem dependências nem arquivos gerados pela instalação.

---

## 🔎 Introdução

AegisX é uma linguagem de programação de cibersegurança desenvolvida do zero em Python 3.

### Características

- **Compilador próprio**: Lexer, Parser, Semantic Analyzer, Optimizer, Bytecode Generator
- **Máquina Virtual**: Stack-based VM com sandbox e sistema de segurança
- **Garbage Collection**: Mark & Sweep para gerenciamento de memória
- **Tratamento de Exceções**: Hierarquia completa de exceções
- **Concorrência**: Threads, Async/Await, Channels, Locks, Semaphores
- **Sistema de Módulos**: Import resolver com cache
- **Debugger Interativo**: Estilo PDB
- **Profiler**: Análise de performance
- **Testes**: Suite completa com pytest e unittest

---

## 💻 Instalação

```bash
# Clone o repositório
git clone https://github.com/aegisx/aegisx.git
cd aegisx

# Execute
python aegisx.py --help
```

---

## 💻 Uso Básico

```bash
# Listar tipos de projetos
python aegisx.py --list-projects

# Criar projeto
python aegisx.py --new meu_projeto scanner

# Executar arquivo
python aegisx.py programa.agx

# Compilar
python aegisx.py -c programa.agx

# Interpretar
python aegisx.py -i programa.agx

# Debugger
python aegisx.py --debug-cmd programa.agx

# Profiler
python aegisx.py --profile programa.agx
```

---

## 🧩 Novos Recursos v2.0

### 1. Garbage Collection
- Mark & Sweep automático
- Estatísticas de memória
- Finalizers

### 2. Exceções Completas
- Hierarquia de exceções (ValueError, TypeError, SecurityException, etc.)
- Blocos try/catch/finally
- Lançamento de exceções customizadas

### 3. Concorrência Avançada
- Threads com Mutex
- Canais (como Go)
- Async/Await com Event Loop
- Futures/Promises

### 4. Sistema de Módulos
- Import com cache
- Resolução de caminhos
- Suporte a módulos Python

### 5. Ferramentas
- Debugger interativo (breakpoints, step, print)
- Profiler (tempo, memória, hot path)
- Testes automatizados

---

## 📌 Sintaxe

### Variáveis
```
variavel x = 10
inteiro idade = 25
texto nome = "AegisX"
booleano ativo = verdadeiro
```

### Funções
```
funcao somar(a: inteiro, b: inteiro) -> inteiro {
    retornar a + b
}

funcao greet(nome: texto) -> texto {
    retornar "Olá, " + nome + "!"
}
```

### Controle de Fluxo
```
se x > 5 {
    imprimir("Maior que 5")
}
senaose x > 3 {
    imprimir("Maior que 3")
}
senao {
    imprimir("Menor ou igual a 3")
}

enquanto x > 0 {
    x = x - 1
}

para variavel i = 0; i < 10; i = i + 1 {
    imprimir(i)
}

paraCada item em lista {
    imprimir(item)
}
```

### Classes (POO)
```
classe Animal {
    variavel nome: texto
    variavel idade: inteiro
    
    construtor(nome: texto, idade: inteiro) {
        isto.nome = nome
        isto.idade = idade
    }
    
    funcao som() -> texto {
        retornar "Som"
    }
}

classe Cao herda Animal {
    funcao som() -> texto {
        retornar "Au au!"
    }
}
```

### Exceções
```
tentar {
    variavel resultado = arriscado()
    se resultado < 0 {
        lancar Excecao("Valor negativo!")
    }
}
capturar (Excecao e) {
    logar("Erro: " + e.mensagem)
}
capturar (ExcecaoIndice e) {
    logar("Indice invalido")
}
finalmente {
    limpar_recursos()
}
```

---

## 🔌 Bibliotecas

### Stdlib Básica
```
- io/          # Arquivos, Console, Path
- math/        # Matemática, Estatísticas, Vetores
- collections/ # Pilha, Fila, Arvore, HashMap, Heap
- utils/       # JSON, Regex, UUID
```

### Cibersegurança
```
- crypto/      # AES, RSA, Hashing, Assinaturas
- net/        # Scanner, Sniffer, HTTP
- auth/       # JWT, OAuth, LDAP, Sessions
- security/   # Sanitizer, Validator, Audit
- forensic/   # Disk, Memory Analysis
- threat/     # Threat Intelligence
- malware/    # Malware Analysis
- web/        # Fuzzer
```

---

## 📌 Projetos

Templates disponíveis:
- `scanner` - Scanner de rede
- `crypto` - Sistema de criptografia
- `audit` - Sistema de auditoria
- `auth` - Sistema de autenticação
- `vulnerability` - Analisador de vulnerabilidades
- `firewall` - Simulador de firewall
- `template` - Projeto vazio

---

## 🔒 Segurança

### Permissões
```
permissao "security.net.scan"
permissao "crypto.hash"
permissao "filesystem.read"
```

### Sandbox
- Isolamento de código não confiável
- Controle de acesso a recursos
- Limite de memória e tempo

### Auditoria
```
logar("Acesso concedido")
logar("Operacao: " + operacao)
```

---

## 📌 Ferramentas

### Debugger
```bash
python tools/aegisx_debug.py programa.agx
# Comandos: break, step, continue, print, locals, stack
```

### Profiler
```bash
python tools/profiler.py programa.agx
# Relatório: tempo por função, hot path, memória
```

---

## 🧪 Testes

```bash
# Executar todos os testes
python -m pytest tests/

# Teste específico
python -m pytest tests/test_vm.py -v

# Com coverage
python -m pytest tests/ --cov
```

---

## 📝 Exemplos

Veja `exemplos/` para 24+ exemplos:
- ex001-020: Básico ao avançado
- ex021: Concorrência
- ex022: Exceções
- ex023: POO
- ex024: Estruturas de dados

---

## 🧠 Arquitetura

```
AegisX/
├── aegisx.py           # CLI principal
├── executor_avancado.py # Executor atualizado
├── compiler/           # Compilador
│   ├── lexer.py       # Analisador léxico
│   ├── parser.py      # Analisador sintático
│   ├── semantic.py    # Analisador semântico
│   ├── optimizer.py   # Otimizador
│   ├── codegen.py     # Gerador de bytecode
│   └── import_resolver.py # Módulos
├── vm/                 # Máquina Virtual
│   ├── machine.py     # VM principal
│   ├── gc.py          # Garbage Collector
│   ├── exceptions.py  # Sistema de exceções
│   ├── concurrency.py # Threads, Locks, Channels
│   └── async.py       # Async/Await
├── security/          # Sistema de segurança
├── stdlib/            # Biblioteca padrão
├── tools/             # Ferramentas
│   ├── aegisx_debug.py # Debugger
│   └── profiler.py    # Profiler
└── tests/             # Testes unitários
```

---

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças
4. Push para a branch
5. Crie um Pull Request

---

## ❓ Perguntas frequentes

**Depende de algum gerador de parser?**
Não. O compilador e a máquina virtual são escritos no próprio projeto.

**Posso testar um site com ela?**
Só se for seu ou se houver autorização.

---

## 📄 Licença

MIT, conforme declarado no projeto.

---

<div align="center">

Feito por [Estevam Souza](https://www.estevamsouza.com.br)

</div>
