# AegisX - Documentação Completa

## Índice

1. [Introdução](#introdução)
2. [Instalação](#instalação)
3. [Uso Básico](#uso-básico)
4. [Sintaxe](#sintaxe)
5. [Bibliotecas](#bibliotecas)
6. [Projetos](#projetos)
7. [Segurança](#segurança)

---

## Introdução

AegisX é uma linguagem de programação de cibersegurança desenvolvida em Python 3.

### Características

- **Compilador próprio**: Gera bytecode para VM personalizada
- **Interpretador**: Execução direta de código-fonte
- **Máquina Virtual**: Stack-based VM com sandbox
- **Sistema de Segurança**: Permissões, sandbox, auditoria
- **Módulos de Cibersegurança**: Scanner, crypto, forensic, etc.

---

## Instalação

```bash
# Clone o repositório
git clone https://github.com/aegisx/aegisx.git
cd aegisx

# Execute
python aegisx.py --help
```

---

## Uso Básico

```bash
# Listar tipos de projetos
python aegisx.py --list-projects

# Criar projeto
python aegisx.py --new meu_projeto template

# Executar código
python aegisx.py -i arquivo.aegisx
python aegisx.py arquivo.aegisx
```

---

## Sintaxe

### Variáveis

```aegisx
variavel x = 10
constante PI = 3.14159
texto nome = "AegisX"
```

### Funções

```aegisx
funcao somar(a: inteiro, b: inteiro) -> inteiro {
    retornar a + b
}
```

### Classes

```aegisx
classe Pessoa {
    construtor(nome: texto) {
        isto.nome = nome
    }
}
```

---

## Bibliotecas

### stdlib/exploit
Laboratório de exploits para educação.

### stdlib/forensic
Análise forense de disco e memória.

### stdlib/threat
Inteligência de ameaças e IOC.

### stdlib/malware
Análise de malware.

### stdlib/crypto
Criptografia avançada.

### stdlib/net
Scanner de rede e sniffer.

### stdlib/web
Fuzzer web e ferramentas de segurança.

### stdlib/auth
JWT, OAuth, autenticação.

### stdlib/secure
Codificação e decodificação segura.

---

## Projetos

Veja exemplos em `exemplos/projects/`:

- `scanner_projeto.agx` - Scanner de rede
- `crypto_projeto.agx` - Criptografia

---

## Segurança

### Níveis de Confiança

- `low`: Acesso mínimo
- `medium`: Acesso moderado
- `high`: Acesso completo
- `root-lab`: Acesso total (laboratório)

### Permissões

```aegisx
permissao "security.net.scan"
permissao "security.crypto.hash"
```

---

## Licença

MIT License - Uso ético autorizado.
