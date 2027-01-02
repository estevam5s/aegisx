# AegisX - Sintaxe e Variáveis

## Índice

1. [Variáveis](#variáveis)
2. [Tipos de Dados](#tipos-de-dados)
3. [Operadores](#operadores)
4. [Controle de Fluxo](#controle-de-fluxo)
5. [Funções](#funções)
6. [Comentários](#comentários)

---

## Variáveis

### Declaração de Variáveis

Em AegisX, você pode declarar variáveis de três formas:

```aegisx
# Variável mutável
variavel nome = "AegisX"
variavel idade = 25
variavel preco = 19.99

# Constante (não pode ser alterada)
constante PI = 3.14159
constante MAX_TENTATIVAS = 3

# Variável imutável
imutavel valor_fixo = 100
```

### Regras para Nomes

- Devem começar com letra ou underscore
- Podem conter letras, números e underscores
- Não podem ser palavras reservadas

```aegisx
# Nomes válidos
variavel nome = "teste"
variavel _privado = 10
variavel nomeCompleto = "Teste"

# Nomes inválíveis
# variavel 123numero = 10  # Erro!
# variavel class = "teste"  # Erro! (class é palavra reservada)
```

---

## Tipos de Dados

### Tipos Primitivos

```aegisx
# Inteiro - Números inteiros
variavel inteiro idade = 25
variavel negativo = -10
variavel binario = 0b1010

# Decimal - Números com ponto flutuante
variavel decimal preco = 19.99
variavel pi = 3.14159

# Booleano - Verdadeiro ou Falso
variavel booleano ativo = verdadeiro
variavel booleano desativado = falso

# Texto - Strings
variavel texto nome = "AegisX"
variavel caractere letra = 'A'

# Bytes - Dados binários
variavel bytes dados = b"dados"
```

### Tipos Compostos

```aegisx
# Lista - Array dinâmico
variavel lista numeros = [1, 2, 3, 4, 5]
variavel lista textos = ["ola", "mundo"]

# Dicionário - Hash map
variavel dicionario pessoa = {
    "nome": "Joao",
    "idade": 30,
    "cidade": "SP"
}

# Tupla - Lista imutável
variavel tupla coordenadas = (10, 20)

# Conjunto - Unique values
variavel conjunto numeros_unicos = {1, 2, 3, 4, 5}
```

---

## Operadores

### Operadores Aritméticos

```aegisx
variavel a = 10
variavel b = 3

variavel soma = a + b         # 13
variavel subtracao = a - b    # 7
variavel multiplicacao = a * b  # 30
variavel divisao = a / b      # 3.333...
variavel modulo = a % b       # 1
variavel potencia = a ** 2    # 100
```

### Operadores de Comparação

```aegisx
variavel x = 10
variavel y = 20

x == y    # Igualdade - falso
x != y    # Diferente - verdadeiro
x > y     # Maior - falso
x < y     # Menor - verdadeiro
x >= y    # Maior ou igual - falso
x <= y    # Menor ou igual - verdadeiro
```

### Operadores Lógicos

```aegisx
variavel a = verdadeiro
variavel b = falso

a e b     # AND - falso
a ou b    # OR - verdadeiro
nao a     # NOT - falso
nao b     # NOT - verdadeiro
```

---

## Controle de Fluxo

### Estrutura SE

```aegisx
variavel nota = 85

se nota >= 90 {
    imprimir("Excelente!")
} senaose nota >= 70 {
    imprimir("Aprovado!")
} senao {
    imprimir("Reprovado!")
}
```

### Estrutura ESCOLHA

```aegisx
variavel dia = 3

escolha dia {
    caso 1:
        imprimir("Domingo")
    caso 2:
        imprimir("Segunda")
    caso 3:
        imprimir("Terca")
    padrao:
        imprimir("Outro dia")
}
```

### Loop PARA

```aegisx
para variavel i = 0; i < 5; i = i + 1 {
    imprimir("i = " + texto(i))
}
```

### Loop ENQUANTO

```aegisx
variavel contador = 0

enquanto contador < 5 {
    imprimir("contador = " + texto(contador))
    contador = contador + 1
}
```

---

## Funções

### Declaração de Função

```aegisx
funcao somar(a: inteiro, b: inteiro) -> inteiro {
    retornar a + b
}

funcao saudar(nome: texto) -> texto {
    retornar "Ola, " + nome + "!"
}

funcao procedimento() -> vazio {
    imprimir("Este e um procedimento")
}
```

### Chamada de Função

```aegisx
variavel resultado = somar(5, 3)
imprimir(resultado)  # 8

variavel mensagem = saudar("Mundo")
imprimir(mensagem)  # Ola, Mundo!
```

---

## Comentários

```aegisx
# Este e um comentario de linha

/*
   Este e um
   comentario de
   bloco
*/
```

---

## Palavras Reservadas

| Palavra | Descrição |
|---------|-----------|
| `se` | Condicional |
| `senao` | Alternativa |
| `enquanto` | Loop condicional |
| `para` | Loop contador |
| `funcao` | Declaração de função |
| `variavel` | Variável mutável |
| `constante` | Constante |
| `retornar` | Retorno de função |
| `verdadeiro` | Booleano true |
| `falso` | Booleano false |
