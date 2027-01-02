# AegisX - Programação Orientada a Objetos (OOP)

## Índice

1. [Introdução ao OOP](#introdução-ao-oop)
2. [Classes](#classes)
3. [Objetos](#objetos)
4. [Encapsulamento](#encapsulamento)
5. [Herança](#herança)
6. [Polimorfismo](#polimorfismo)
7. [Interfaces](#interfaces)
8. [Exemplos Práticos](#exemplos-práticos)

---

## Introdução ao OOP

A Programação Orientada a Objetos (OOP) é um paradigma de programação que usa "objetos" - estruturas de dados que contêm dados (atributos) e código (métodos).

### Pilares do OOP

1. **Encapsulamento** - Esconder detalhes internos
2. **Herança** - Reutilizar código
3. **Polimorfismo** - Múltiplas formas
4. **Abstração** - Simplificar complexidade

---

## Classes

### Definição de Classe

```aegisx
classe Pessoa {
    # Construtor
    construtor(nome: texto, idade: inteiro) {
        isto.nome = nome
        isto.idade = idade
    }
    
    # Metodo
    funcao apresentar() -> texto {
        retornar "Ola, meu nome e " + isto.nome
    }
    
    # Getter
    funcao obter_nome() -> texto {
        retornar isto.nome
    }
    
    # Setter
    funcao definir_nome(novo_nome: texto) {
        isto.nome = novo_nome
    }
}
```

### Classe com Propriedades

```aegisx
classe ContaBancaria {
    construtor(titular: texto, saldo: decimal) {
        isto.titular = titular
        isto.saldo = saldo
        isto.bloqueada = falso
    }
    
    funcao depositar(valor: decimal) -> booleano {
        se valor > 0 {
            isto.saldo = isto.saldo + valor
            retornar verdadeiro
        }
        retornar falso
    }
    
    funcao sacar(valor: decimal) -> booleano {
        se valor > 0 e valor <= isto.saldo e nao isto.bloqueada {
            isto.saldo = isto.saldo - valor
            retornar verdadeiro
        }
        retornar falso
    }
    
    funcao consultar_saldo() -> decimal {
        retornar isto.saldo
    }
}
```

---

## Objetos

### Criando Objetos

```aegisx
# Criar instancia
variavel pessoa1 = Pessoa("Joao", 30)
variavel pessoa2 = Pessoa("Maria", 25)

# Acessar metodos
imprimir(pessoa1.apresentar())
imprimir(pessoa2.obter_nome())

# Criar conta
variavel conta = ContaBancaria("Joao", 1000.00)
conta.depositar(500.00)
imprimir("Saldo: " + texto(conta.consultar_saldo()))
```

---

## Encapsulamento

### Níveis de Visibilidade

```aegisx
classe Usuario {
    # Publico - acessivel everywhere
    publiko nome = "default"
    
    # Privado - apenas dentro da classe
    privado senha = "123456"
    
    # Protegido - subclasse
    protegido id = 0
    
    funcao validar_senha(input: texto) -> booleano {
        # Pode acessar privado
        retornar input == isto.senha
    }
}
```

### Getters e Setters

```aegisx
classe Produto {
    construtor(nome: texto, preco: decimal) {
        isto._nome = nome
        isto._preco = preco
    }
    
    # Getter
    funcao obter_nome() -> texto {
        retornar isto._nome
    }
    
    # Setter
    funcao definir_preco(novo_preco: decimal) {
        se novo_preco >= 0 {
            isto._preco = novo_preco
        }
    }
}
```

---

## Herança

### Classe Base e Subclasse

```aegisx
# Classe base
classe Animal {
    construtor(nome: texto) {
        isto.nome = nome
    }
    
    funcao fazer_som() -> texto {
        retornar "Som generic"
    }
    
    funcao mover() -> texto {
        retornar "Movendo..."
    }
}

# Classe derivada
classe Cao inherits Animal {
    construtor(nome: texto) {
        isto.nome = nome  # Chama construtor pai
    }
    
    # Sobrescrever metodo
    funcao fazer_som() -> texto {
        retornar "Au au!"
    }
}

classe Gato inherits Animal {
    construtor(nome: texto) {
        isto.nome = nome
    }
    
    funcao fazer_som() -> texto {
        retornar "Miau!"
    }
}
```

### Usando Herança

```aegisx
variavel dog = Cao("Rex")
variavel cat = Gato("Felix")

imprimir(dog.fazer_som())  # Au au!
imprimir(cat.fazer_som())  # Miau!
imprimir(dog.mover())      # Movendo...
```

---

## Polimorfismo

### Métodos com Mesmo Nome

```aegisx
classe Forma {
    funcao calcular_area() -> decimal {
        retornar 0
    }
}

classe Retangulo inherits Forma {
    construtor(base: decimal, altura: decimal) {
        isto.base = base
        isto.altura = altura
    }
    
    funcao calcular_area() -> decimal {
        retornar isto.base * isto.altura
    }
}

classe Circulo inherits Forma {
    construtor(raio: decimal) {
        isto.raio = raio
    }
    
    funcao calcular_area() -> decimal {
        retornar 3.14159 * isto.raio ** 2
    }
}
```

---

## Interfaces

### Definição de Interface

```aegisx
interface Renderizavel {
    funcao renderizar()
    funcao obter_tamanho() -> texto
}

interface Comparavel {
    funcao comparar(outro) -> inteiro
}
```

### Implementando Interface

```aegisx
classe Imagem implements Renderizavel {
    construtor(arquivo: texto) {
        isto.arquivo = arquivo
    }
    
    funcao renderizar() {
        # Renderizar imagem
    }
    
    funcao obter_tamanho() -> texto {
        retornar "1920x1080"
    }
}
```

---

## Exemplos Práticos

### Exemplo 1: Sistema de Login

```aegisx
classe Usuario {
    construtor(login: texto, senha: texto) {
        isto.login = login
        isto.senha = senha
        isto.ativo = verdadeiro
    }
    
    funcao autenticar(senha_input: texto) -> booleano {
        retornar isto.senha == senha_input e isto.ativo
    }
    
    funcao alterar_senha(nova_senha: texto) {
        isto.senha = nova_senha
    }
}

classe SistemaLogin {
    construtor() {
        isto.usuarios = []
    }
    
    funcao cadastrar(login: texto, senha: texto) {
        variavel novo = Usuario(login, senha)
        isto.usuarios.adicionar(novo)
    }
    
    funcao login(login: texto, senha: texto) -> booleano {
        paraCada usuario em isto.usuarios {
            se usuario.login == login {
                retornar usuario.autenticar(senha)
            }
        }
        retornar falso
    }
}
```

### Exemplo 2: Sistema de Estoque

```aegisx
classe Produto {
    construtor(codigo: texto, nome: texto, quantidade: inteiro) {
        isto.codigo = codigo
        isto.nome = nome
        isto.quantidade = quantidade
    }
    
    funcao adicionar_estoque(qtd: inteiro) {
        isto.quantidade = isto.quantidade + qtd
    }
    
    funcao remover_estoque(qtd: inteiro) -> booleano {
        se qtd <= isto.quantidade {
            isto.quantidade = isto.quantidade - qtd
            retornar verdadeiro
        }
        retornar falso
    }
}
```

---

## Boas Práticas OOP

1. **Single Responsibility** - Uma classe, uma responsabilidade
2. **Naming significativos** - Use nomes claros
3. **Evite classes gigantes** - Divida em partes menores
4. **Use herança com moderação** - Prefira composição
5. **Encapsule dados** - Limite acesso a atributos
6. **Programe para interface** - Não para implementação
