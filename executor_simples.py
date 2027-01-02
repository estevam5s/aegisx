# AegisX - Interpretador Simplificado para Exemplos
# Executa apenas funções básicas

def executar_codigo_aegisx(codigo):
    """Interpreta código AegisX básico"""
    
    linhas = codigo.strip().split('\n')
    
    funcoes = {}
    funcao_atual = None
    corpo_atual = []
    
    # Primeira pass: encontrar funções
    for linha in linhas:
        linha = linha.strip()
        
        if linha.startswith('funcao '):
            # Encontrou definição de função
            if funcao_atual:
                funcoes[funcao_atual] = corpo_atual
            
            # Extrair nome da função
            parte = linha.replace('funcao ', '')
            if '(' in parte:
                nome_funcao = parte.split('(')[0].strip()
            else:
                nome_funcao = parte.split('{')[0].strip()
            
            funcao_atual = nome_funcao
            corpo_atual = []
        
        elif linha.startswith('}') or linha == '':
            continue
        elif funcao_atual:
            corpo_atual.append(linha)
    
    # Adicionar última função
    if funcao_atual:
        funcoes[funcao_atual] = corpo_atual
    
    # Executar função 'principal' se existir
    if 'principal' in funcoes:
        executar_funcao(funcoes, 'principal')
    else:
        # Executar tudo em ordem
        for nome, corpo in funcoes.items():
            executar_funcao(funcoes, nome)


def executar_funcao(funcoes, nome):
    """Executa uma função"""
    corpo = funcoes[nome]
    
    variaveis = {}
    
    for linha in corpo:
        linha = linha.strip()
        
        # Pular linhas vazias
        if not linha:
            continue
        
        # Declarar variável
        if linha.startswith('variavel '):
            # Simplificado: suporta apenas 'variavel nome = valor'
            parte = linha.replace('variavel ', '')
            if '=' in parte:
                nome_var, valor = parte.split('=', 1)
                nome_var = nome_var.strip()
                valor = valor.strip()
                
                # Converter para tipo adequado
                if valor.startswith('"') and valor.endswith('"'):
                    valor = valor[1:-1]
                elif valor.isdigit():
                    valor = int(valor)
                elif valor == 'verdadeiro':
                    valor = True
                elif valor == 'falso':
                    valor = False
                
                variaveis[nome_var] = valor
        
        # Imprimir
        elif linha.startswith('imprimir('):
            # Extrair conteúdo
            inicio = linha.find('(') + 1
            fim = linha.rfind(')')
            conteudo = linha[inicio:fim].strip()
            
            # Avaliar expressão
            resultado = avaliar_expressao(conteudo, variaveis)
            print(resultado)
        
        # Operações aritméticas (simplificado)
        elif '+' in linha:
            partes = linha.split('+')
            if len(partes) == 2:
                var_nome = partes[0].strip().replace('variavel ', '')
                val = partes[1].strip()
                if val.isdigit():
                    variaveis[var_nome] = int(val)
                else:
                    # Tentar resolver
                    if val in variaveis:
                        variaveis[var_nome] = variaveis[val]
                    elif val.isdigit():
                        variaveis[var_nome] = int(val)


def avaliar_expressao(expr, variaveis):
    """Avalia uma expressão simples"""
    expr = expr.strip()
    
    # String literal
    if expr.startswith('"') and expr.endswith('"'):
        return expr[1:-1]
    
    # Concatenação com +
    if '+' in expr:
        partes = expr.split('+')
        resultado = ''
        for parte in partes:
            parte = parte.strip()
            if parte in variaveis:
                resultado += str(variaveis[parte])
            elif parte.startswith('"') and parte.endswith('"'):
                resultado += parte[1:-1]
            else:
                resultado += parte
        return resultado
    
    # Variável
    if expr in variaveis:
        return variaveis[expr]
    
    # Texto()
    if expr.startswith('texto('):
        arg = expr[5:-1].strip()
        if arg in variaveis:
            return str(variaveis[arg])
        return str(arg)
    
    return expr


if __name__ == '__main__':
    # Testes
    codigo = """
funcao principal() {
    variavel x = 10
    variavel y = 20
    variavel z = x + y
    imprimir("Resultado: " + texto(z))
}

principal()
"""
    executar_codigo_aegisx(codigo)
