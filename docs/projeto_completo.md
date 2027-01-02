# AegisX - Documentação Completa do Projeto

## Visão Geral do Projeto

AegisX é uma linguagem de programação de cibersegurança desenvolvida inteiramente em Python 3. O projeto foi criado para ser uma linguagem especializada em segurança ética, com compilador próprio, interpretador, máquina virtual e módulos específicos para operações de cibersegurança.

---

## Resumo Final do Projeto

### Estatísticas do Projeto

- **40+ arquivos Python** no total
- **20 bibliotecas stdlib** de cibersegurança completas
- **5 documentações** completas
- **20 exemplos** de código

---

## Estrutura de Diretórios

```
AegisX/
├── aegisx.py                   # CLI principal
├── executor.py                 # Executor simplificado
├── executor_simples.py         # Executor fallback
├── prompt.md                  # Especificação original
├── melhorias.md               # Requisitos de melhorias
│
├── compiler/                  # Compilador
│   ├── lexer.py              # Analisador léxico
│   ├── parser.py             # Parser + AST
│   ├── semantic.py           # Analisador semântico
│   ├── optimizer.py          # Otimizador
│   └── codegen.py            # Gerador de bytecode
│
├── vm/                       # Máquina Virtual
│   └── machine.py            # VM stack-based
│
├── security/                 # Sistema de Segurança
│   ├── permissions.py        # Gerenciador de permissões
│   ├── sandbox.py            # Sistema de sandbox
│   └── audit.py              # Sistema de auditoria
│
├── stdlib/                   # Bibliotecas Padrão
│   ├── net/                 # Módulos de rede
│   │   ├── scan.py
│   │   ├── scanner.py
│   │   └── sniff.py
│   │
│   ├── crypto/              # Criptografia
│   │   ├── core.py
│   │   └── advanced.py
│   │
│   ├── exploit/            # Laboratório de exploits
│   │   └── lab.py
│   │
│   ├── forensic/           # Análise forense
│   │   ├── disk.py
│   │   └── memory.py
│   │
│   ├── threat/            # Inteligência de ameaças
│   │   └── intel.py
│   │
│   ├── malware/           # Análise de malware
│   │   └── analysis.py
│   │
│   ├── web/               # Segurança web
│   │   └── fuzzer.py
│   │
│   ├── auth/              # Autenticação
│   │   └── jwt.py
│   │
│   └── secure/            # Codificação segura
│       └── encoder.py
│
├── data/                    # Estruturas de Dados
│   ├── structures/
│   │   └── list.py
│   └── patterns/
│       └── __init__.py
│
├── benchmarks/               # Benchmarks
│   └── __init__.py
│
├── docs/                     # Documentação
│   ├── instalacao.md        # Guia de instalação
│   ├── sintaxe.md           # Sintaxe da linguagem
│   ├── oop.md               # Programação Orientada a Objetos
│   ├── solid.md             # Princípios SOLID
│   └── README.md             # Visão geral
│
└── exemplos/                 # Exemplos
    ├── ex001_hello_world.agx
    ├── ex002_variaveis_tipos.agx
    ├── ex003_operacoes_matematicas.agx
    ├── ex004_condicional_se.agx
    ├── ex005_loop_para.agx
    ├── ex006_loop_enquanto.agx
    ├── ex007_estrutura_escolha.agx
    ├── ex008_funcao_simples.agx
    ├── ex009_recursao.agx
    ├── ex010_tratamento_erros.agx
    ├── ex011_operadores_logicos.agx
    ├── ex012_comparacoes.agx
    ├── ex013_strings.agx
    ├── ex014_break_continue.agx
    ├── ex015_funcoes_tipos.agx
    ├── ex016_validador_email.agx
    ├── ex017_calculadora.agx
    ├── ex018_sistema_login.agx
    ├── ex019_verificacao_senha.agx
    ├── ex020_jogo_adivinhe.agx
    ├── projetos/
    │   ├── scanner_projeto.agx
    │   └── crypto_projeto.agx
    ├── exemplos.aegisx
    └── seguranca.aegisx
```

---

## Componentes Principais

### 1. Compilador (compiler/)

O compilador AegisX é responsável por transformar código-fonte em bytecode executável. Ele é composto por:

- **Lexer**: Analisador léxico que tokeniza o código-fonte
- **Parser**: Constrói a Árvore Sintática Abstrata (AST)
- **Semantic Analyzer**: Verifica tipos, escopo e outras regras semânticas
- **Optimizer**: Aplica otimizações como constant folding
- **Code Generator**: Gera bytecode para a VM

### 2. Máquina Virtual (vm/)

A VM AegisX é uma máquina virtual stack-based que executa o bytecode gerado pelo compilador. Suporta:

- Instruções aritméticas e lógicas
- Controle de fluxo
- Chamadas de função
- Gerenciamento de memória

### 3. Sistema de Segurança (security/)

Sistema completo de segurança com:

- **Permissions**: Gerenciamento de permissões granulares
- **Sandbox**: Isolamento de código não confiável
- **Audit**: Sistema de auditoria e logs

---

## Bibliotecas Stdlib (20 bibliotecas)

### Categorias e Bibliotecas

| Categoria | Biblioteca | Descrição |
|-----------|------------|-----------|
| Rede | net.scan | Scanner de rede |
| Rede | net.scanner | Scanner avançado |
| Rede | net.sniff | Sniffer de pacotes |
| Criptografia | crypto.core | Operações criptográficas básicas |
| Criptografia | crypto.advanced | Criptografia avançada |
| Explorações | exploit.lab | Laboratório de exploits educacional |
| Forense | forensic.disk | Análise de disco |
| Forense | forensic.memory | Análise de memória |
| Ameaças | threat.intel | Inteligência de ameaças |
| Malware | malware.analysis | Análise de malware |
| Web | web.fuzzer | Fuzzer web |
| Autenticação | auth.jwt | Manipulação JWT |
| Codificação | secure.encoder | Codificador seguro |

---

## Documentação

### Arquivos de Documentação

| Arquivo | Conteúdo |
|---------|----------|
| `docs/instalacao.md` | Guia completo de instalação e execução |
| `docs/sintaxe.md` | Sintaxe da linguagem, variáveis, tipos, operadores |
| `docs/oop.md` | Programação Orientada a Objetos |
| `docs/solid.md` | Princípios SOLID |
| `docs/README.md` | Visão geral do projeto |

### Guias Incluídos

1. **Instalação**: Como configurar o ambiente
2. **Sintaxe**: Variáveis, tipos, operadores, controle de fluxo
3. **OOP**: Classes, objetos, herança, polimorfismo
4. **SOLID**: Princípios de design de software

---

## Exemplos (20 exemplos)

### Lista de Exemplos

| # | Arquivo | Descrição |
|---|---------|-----------|
| 1 | ex001_hello_world.agx | Programa Hello World básico |
| 2 | ex002_variaveis_tipos.agx | Declaração de variáveis e tipos |
| 3 | ex003_operacoes_matematicas.agx | Operações matemáticas básicas |
| 4 | ex004_condicional_se.agx | Estrutura condicional SE |
| 5 | ex005_loop_para.agx | Loop PARA |
| 6 | ex006_loop_enquanto.agx | Loop ENQUANTO |
| 7 | ex007_estrutura_escolha.agx | Estrutura ESCOLHA-CASO |
| 8 | ex008_funcao_simples.agx | Funções simples |
| 9 | ex009_recursao.agx | Funções recursivas |
| 10 | ex010_tratamento_erros.agx | Tratamento de exceções |
| 11 | ex011_operadores_logicos.agx | Operadores E, OU, NAO |
| 12 | ex012_comparacoes.agx | Operadores de comparação |
| 13 | ex013_strings.agx | Operações com strings |
| 14 | ex014_break_continue.agx | Comandos BREAK e CONTINUE |
| 15 | ex015_funcoes_tipos.agx | Funções com tipos de retorno |
| 16 | ex016_validador_email.agx | Validador de email |
| 17 | ex017_calculadora.agx | Calculadora com funções |
| 18 | ex018_sistema_login.agx | Sistema de autenticação |
| 19 | ex019_verificacao_senha.agx | Verificação de força de senha |
| 20 | ex020_jogo_adivinhe.agx | Jogo de adivinhar número |

---

## Como Usar

### Executando Exemplos

```bash
# Usando o executor simplificado
python executor.py exemplos/ex001_hello_world.agx

# Usando o CLI
python aegisx.py -i exemplos/ex001_hello_world.agx
```

### Criando Projetos

```bash
# Listar tipos de projetos disponíveis
python aegisx.py --list-projects

# Criar novo projeto
python aegisx.py --new meu_projeto template

# Tipos disponíveis:
# - scanner (Scanner de rede)
# - crypto (Criptografia)
# - audit (Sistema de auditoria)
# - auth (Autenticação)
# - vulnerability (Análise de vulnerabilidades)
# - firewall (Simulador de firewall)
# - template (Projeto vazio)
```

---

## Palavras Reservadas

A linguagem AegisX possui as seguintes palavras reservadas:

### Controle de Fluxo
- se, senao, senaose, escolha, caso, padrao
- para, enquanto, faca, paraCada
- quebrar, continuar, retornar

### Declarações
- variavel, imutavel, constante
- tipo, estrutura, enum, alias
- global, local

### Tipos
- inteiro, decimal, booleano, caractere
- texto, lista, tupla, dicionario, conjunto
- bytes, vazio

### Funções
- funcao, lambda, decorador
- assincrono, aguardar, gerador

### OOP
- classe, objeto, construtor
- herda, interface, abstrata
- publica, privada, protegida
- estatico, final, virtual, sobrescrever

### Segurança
- permissao, auditar, politica
- sandbox, isolado, trustlevel
- autorizar, revogar, logar

---

## Sistema de Segurança

### Níveis de Confiança

- **low**: Acesso mínimo
- **medium**: Acesso moderado
- **high**: Acesso completo
- **root-lab**: Acesso total (laboratório)

### Permissões

O sistema de permissões controla acesso a operações sensíveis:

- security.net.scan
- security.net.connect
- security.packet.sniff
- security.crypto.encrypt
- security.crypto.decrypt
- security.crypto.hash
- security.fs.read
- security.fs.write

---

## Características Técnicas

### Arquitetura

1. **Compilador**: Transforma código-fonte em bytecode
2. **VM Stack-based**: Executa bytecode de forma eficiente
3. **Sandbox**: Isola código não confiável
4. **Sistema de Permissões**: Controle granular de acesso

### Tipos de Dados Suportados

- Inteiros (números inteiros)
- Decimais (números com ponto flutuante)
- Booleanos (verdadeiro/falso)
- Textos (strings)
- Listas (arrays dinâmicos)
- Dicionários (hash maps)
- Tuplas (listas imutáveis)

---

## Próximos Passos

Para continuar aprendendo AegisX:

1. Leia a documentação em `docs/`
2. Execute os exemplos em `exemplos/`
3. Crie seus próprios projetos com `python aegisx.py --new projeto nome`
4. Explore as bibliotecas em `stdlib/`

---

## Licença

MIT License - Uso ético autorizado.

---

**AegisX - Cybersecurity Programming Language**
