# AegisX - Princípios SOLID

## Índice

1. [Introdução](#introdução)
2. [S - Single Responsibility](#s---single-responsibility)
3. [O - Open/Closed](#o---openclosed)
4. [L - Liskov Substitution](#l---liskov-substitution)
5. [I - Interface Segregation](#i---interface-segregation)
6. [D - Dependency Inversion](#d---dependency-inversion)
7. [Aplicando SOLID em AegisX](#aplicando-solid-em-aegisx)

---

## Introdução

SOLID é um acrônimo para cinco princípios de design de software orientado a objetos:

| Letra | Princípio |
|-------|-----------|
| S | Single Responsibility (Responsabilidade Única) |
| O | Open/Closed (Aberto/Fechado) |
| L | Liskov Substitution (Substituição de Liskov) |
| I | Interface Segregation (Segregação de Interface) |
| D | Dependency Inversion (Inversão de Dependência) |

Estes princípios tornam o código mais:
- **Manutenível** - Fácil de alterar
- **Flexível** - Adaptável a mudanças
- **Testável** - Simples de testar
- **Reutilizável** - Componentes reutilizáveis

---

## S - Single Responsibility

### Definição

> Uma classe deve ter apenas uma razão para mudar.

### Exemplo Ruim

```aegisx
# Uma classe com muitas responsabilidades
classe Usuario {
    construtor(nome: texto, email: texto) {
        isto.nome = nome
        isto.email = email
    }
    
    # Responsabilidade 1: Validar
    funcao validar() -> booleano {
        # Validar dados
        retornar verdadeiro
    }
    
    # Responsabilidade 2: Salvar no banco
    funcao salvar() {
        # Salvar no banco
    }
    
    # Responsabilidade 3: Enviar email
    funcao enviar_email() {
        # Enviar email
    }
    
    # Responsabilidade 4: Gerar relatório
    funcao gerar_relatorio() {
        # Gerar relatório
    }
}
```

### Exemplo Bom

```aegisx
# Classe apenas para dados do usuário
classe Usuario {
    construtor(nome: texto, email: texto) {
        isto.nome = nome
        isto.email = email
    }
}

# Responsabilidade: Validar
classe ValidadorUsuario {
    funcao validar(usuario: Usuario) -> booleano {
        retornar verdadeiro
    }
}

# Responsabilidade: Persistir
classe RepositorioUsuario {
    funcao salvar(usuario: Usuario) {
        # Salvar no banco
    }
}

# Responsabilidade: Notificar
classe NotificadorUsuario {
    funcao enviar_email(usuario: Usuario, mensagem: texto) {
        # Enviar email
    }
}

# Responsabilidade: Relatórios
classe RelatorioUsuario {
    funcao gerar(usuario: Usuario) -> texto {
        retornar "Relatório..."
    }
}
```

---

## O - Open/Closed

### Definição

> Entidades de software devem ser abertas para extensão mas fechadas para modificação.

### Exemplo Ruim

```aegisx
classe CalculadoraDesconto {
    funcao calcular(valor: decimal, tipo: texto) -> decimal {
        se tipo == "VIP" {
            retornar valor * 0.10
        } senaose tipo == "Premium" {
            retornar valor * 0.05
        } senaose tipo == "Standard" {
            retornar valor * 0.02
        }
        # Para adicionar novo tipo, precisa modificar esta função!
        retornar 0
    }
}
```

### Exemplo Bom

```aegisx
# Interface para estratégia de desconto
interface EstrategiaDesconto {
    funcao aplicar(valor: decimal) -> decimal
}

classe DescontoVIP implements EstrategiaDesconto {
    funcao aplicar(valor: decimal) -> decimal {
        retornar valor * 0.10
    }
}

classe DescontoPremium implements EstrategiaDesconto {
    funcao aplicar(valor: decimal) -> decimal {
        retornar valor * 0.05
    }
}

classe DescontoStandard implements EstrategiaDesconto {
    funcao aplicar(valor: decimal) -> decimal {
        return valor * 0.02
    }
}

classe Calculadora {
    funcao calcular(valor: decimal, estrategia: EstrategiaDesconto) -> decimal {
        retornar estrategia.aplicar(valor)
    }
}
```

---

## L - Liskov Substitution

### Definição

> Objetos de uma classe derivada devem poder substituir objetos da classe base sem quebrar a aplicação.

### Exemplo

```aegisx
# Classe base: Pássaro
classe Passaro {
    funcao voar() -> texto {
        retornar "Voando..."
    }
}

# Classe derivada: Pinguim
# Pinguins NÃO voam! Isso viola Liskov.
classe Pinguim inherits Passaro {
    funcao voar() -> texto {
        # Pinguins não podem voar!
        # Solução: Não herdar de Passaro
        retornar "Pinguins não voam"
    }
}
```

### Correto

```aegisx
classe Ave {
    funcao mover() -> texto {
        retornar "Movendo..."
    }
}

classe PassaroAereo inherits Ave {
    funcao mover() -> texto {
        retornar "Voando..."
    }
}

classe Pinguim inherits Ave {
    funcao mover() -> texto {
        retornar "Nadando..."
    }
}
```

---

## I - Interface Segregation

### Definição

> Classes não devem ser forçadas a implementar interfaces que não usam.

### Exemplo Ruim

```aegisx
# Interface grande com métodos desnecessários
interface MaquinaCompleta {
    funcao imprimir()
    funcao digitalizar()
    funcao fax()
}

# Multifuncional implementa tudo
classe ImpressoraMultifuncional implements MaquinaCompleta {
    funcao imprimir() { }
    funcao digitalizar() { }
    funcao fax() { }
}

# Impressora simples FORÇADA a implementar métodos desnecessários
classe ImpressoraSimples implements MaquinaCompleta {
    funcao imprimir() { }
    funcao digitalizar() { }  # Não precisa!
    funcao fax() { }          # Não precisa!
}
```

### Correto

```aegisx
# Interfaces específicas
interface Impressora {
    funcao imprimir()
}

interface Digitalizadora {
    funcao digitalizar()
}

interface Fax {
    funcao fax()
}

# Cada classe implementa apenas o que precisa
classe ImpressoraSimples implements Impressora {
    funcao imprimir() { }
}

classe ImpressoraCompleta implements Impressora, Digitalizadora {
    funcao imprimir() { }
    funcao digitalizar() { }
}
```

---

## D - Dependency Inversion

### Definição

> Módulos de alto nível não devem depender de módulos de baixo nível. Ambos devem depender de abstrações.

### Exemplo Ruim

```aegisx
# Alto nível depende de implementação específica
classe PedidoService {
    funcao processar(pedido) {
        # Depende de implementação concreta!
        variavel mysql = MySQLRepository()
        mysql.salvar(pedido)
        
        variavel email = SMTPService()
        email.enviar(pedido)
    }
}
```

### Correto

```aegisx
# Abstração
interface Repositorio {
    funcao salvar(dados)
}

interface Notificador {
    funcao enviar(mensagem)
}

# Implementações concretas
classe MySQLRepository implements Repositorio {
    funcao salvar(dados) { }
}

classe EmailService implements Notificador {
    funcao enviar(mensagem) { }
}

# Alto nível depende de abstrações
classe PedidoService {
    construtor(repositorio: Repositorio, notificador: Notificador) {
        isto.repositorio = repositorio
        isto.notificador = notificador
    }
    
    funcao processar(pedido) {
        isto.repositorio.salvar(pedido)
        isto.notificador.enviar("Pedido processado")
    }
}
```

---

## Aplicando SOLID em AegisX

### Exemplo Completo

```aegisx
# 1. Interface (I)
interface Persistivel {
    funcao salvar()
    funcao carregar()
}

interface Notificavel {
    funcao notificar(mensagem: texto)
}

# 2. Implementações (O, D)
classe ArquivoTexto implements Persistivel {
    funcao salvar() { }
    funcao carregar() { }
}

classe BancoDados implements Persistivel {
    funcao salvar() { }
    funcao carregar() { }
}

classe Email implements Notificavel {
    funcao notificar(mensagem: texto) { }
}

# 3. Classes com responsabilidade única (S)
classe Pedido {
    construtor(itens: lista) {
        isto.itens = itens
        isto.status = "pendente"
    }
}

# 4. Service com inversão de dependência (D)
classe PedidoService {
    construtor(persistencia: Persistivel, notificador: Notificavel) {
        isto.persistencia = persistencia
        isto.notificador = notificador
    }
    
    funcao processar(pedido: Pedido) {
        pedido.status = "processado"
        isto.persistencia.salvar()
        isto.notificador.notificar("Pedido processado")
    }
}
```

---

## Resumo

| Princípio | Resumo |
|-----------|--------|
| **S** | Uma classe, uma responsabilidade |
| **O** | Aberto para extensão, fechado para modificação |
| **L** | Subclasses devem substituir a base |
| **I** | Interfaces pequenas e específicas |
| **D** | Dependa de abstrações, não de concreções |
