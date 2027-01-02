# AegisX - Guia de Instalação e Execução

## Índice

1. [Requisitos](#requisitos)
2. [Instalação](#instalação)
3. [Estrutura do Projeto](#estrutura-do-projeto)
4. [Como Executar](#como-executar)
5. [Comandos CLI](#comandos-cli)
6. [Primeiro Programa](#primeiro-programa)
7. [Compilação](#compilação)
8. [Execução de Bytecode](#execução-de-bytecode)
9. [Solução de Problemas](#solução-de-problemas)

---

## Requisitos

### Software Necessário

- **Python 3.8+** - Interpreter Python 3.8 ou superior
- **Sistema Operacional** - Windows, Linux ou macOS

### Verificando a Instalação do Python

```bash
# Verificar versão do Python
python --version

# ou
python3 --version
```

---

## Instalação

### 1. Clonar o Repositório

```bash
git clone https://github.com/aegisx/aegisx.git
cd aegisx
```

### 2. Estrutura de Arquivos

Após a instalação, você terá:

```
AegisX/
├── aegisx.py              # Executável principal
├── compiler/              # Compilador
├── vm/                   # Máquina Virtual
├── security/             # Sistema de Segurança
├── stdlib/               # Bibliotecas Padrão
├── data/                 # Estruturas de Dados
├── benchmarks/           # Benchmarks
├── exemplos/             # Exemplos
└── docs/                # Documentação
```

---

## Como Executar

### Executando o Help

```bash
python aegisx.py --help
```

Saída:
```
usage: aegisx.py [-h] [-c] [-r] [-i] [-o OUTPUT]
                 [-t {low,medium,high,root-lab}] [-p [PERMISSIONS ...]] [-v]
                 [-d] [--new NOME TIPO] [--list-projects]
                 [file]

AegisX - Cybersecurity Programming Language
```

### Listando Projetos Disponíveis

```bash
python aegisx.py --list-projects
```

---

## Comandos CLI

### Criar Novo Projeto

```bash
# Sintaxe
python aegisx.py --new NOME_DO_PROJETO TIPO

# Exemplos
python aegisx.py --new meu_scanner scanner
python aegisx.py --new meu_crypto crypto
python aegisx.py --new minha_audit audit
python aegisx.py --new meu_auth auth
python aegisx.py --new meu_projeto template
```

### Tipos de Projetos

| Tipo | Descrição |
|------|-----------|
| `scanner` | Scanner de rede |
| `crypto` | Sistema de criptografia |
| `audit` | Sistema de auditoria |
| `auth` | Sistema de autenticação |
| `vulnerability` | Analisador de vulnerabilidades |
| `firewall` | Simulador de firewall |
| `template` | Projeto vazio |

### Interpretar Código Fonte

```bash
python aegisx.py -i arquivo.aegisx
# ou
python aegisx.py arquivo.aegisx
```

### Compilar para Bytecode

```bash
python aegisx.py -c arquivo.aegisx -o output.agx
```

### Executar Bytecode

```bash
python aegisx.py -r programa.agx
```

### Níveis de Confiança

```bash
python aegisx.py -i arquivo.aegisx -t high
python aegisx.py -i arquivo.aegisx -t root-lab
```

---

## Primeiro Programa

### Criando o Arquivo

Crie um arquivo chamado `ola_mundo.aegisx`:

```aegisx
# Meu primeiro programa em AegisX

imprimir("Ola, AegisX!")
imprimir("Bem-vindo a linguagem de programacao de ciberseguranca!")
```

### Executando

```bash
python aegisx.py -i ola_mundo.aegisx
```

Saída esperada:
```
Ola, AegisX!
Bem-vindo a linguagem de programacao de ciberseguranca!
```

---

## Compilação

### Compilando para Bytecode

```bash
python aegisx.py -c programa.aegisx -o programa.agx
```

Isso criará um arquivo `programa.agx` contendo o bytecode compilado.

### Executando Bytecode

```bash
python aegisx.py -r programa.agx
```

---

## Execução de Bytecode

### Formato .agx

O arquivo bytecode contém:
- Header: `AEGX` (4 bytes)
- Versão (2 bytes)
- Bytecode (instruções)

### Vantagens do Bytecode

1. **Execução mais rápida** - Não precisa recompilar
2. **Portabilidade** - Funciona em qualquer plataforma com Python
3. **Proteção** - Código fonte não visível

---

## Solução de Problemas

### Erro: "ModuleNotFoundError"

```bash
# Verificar se está no diretório correto
cd caminho/para/aegisx
python aegisx.py --help
```

### Erro: "Permission Denied"

```bash
# No Linux/Mac
chmod +x aegisx.py
./aegisx.py --help
```

### Verbose Mode

Use `-v` para ver mensagens detalhadas:

```bash
python aegisx.py -i arquivo.aegisx -v
```

### Debug Mode

Use `-d` para debug:

```bash
python aegisx.py -i arquivo.aegisx -d
```

---

## Próximos Passos

- Leia o guia de [Sintaxe](./sintaxe.md)
- Explore os [Exemplos](./exemplos.md)
- Learn about [OOP](./oop.md)
- See [SOLID Principles](./solid.md)
