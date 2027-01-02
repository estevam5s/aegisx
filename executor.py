# AegisX - Executor Simplificado

import re
import sys


def executar(codigo):
    """Executa código AegisX de forma simplificada"""
    
    linhas = codigo.strip().split('\n')
    output = []
    variaveis = {}
    funcoes = {}
    funcao_atual = None
    corpo_funcao = []
    
    # Primeira passagem: encontrar funções
    for linha in linhas:
        linha = linha.strip()
        
        if linha.startswith('#') or linha == '':
            continue
            
        if linha.startswith('funcao '):
            parte = linha.replace('funcao ', '')
            if '(' in parte:
                nome_funcao = parte.split('(')[0].strip()
            else:
                nome_funcao = parte.split('{')[0].strip()
            funcao_atual = nome_funcao
            corpo_funcao = []
        elif linha == '}' and funcao_atual:
            funcoes[funcao_atual] = corpo_funcao
            funcao_atual = None
        elif funcao_atual:
            corpo_funcao.append(linha)
        elif not funcao_atual:
            # Executar comandos fora de funções
            resultado = executar_linha(linha, variaveis, funcoes, output)
            if resultado is not None:
                output.append(str(resultado))
    
    return output


def executar_linha(linha, variaveis, funcoes, output):
    """Executa uma linha de código"""
    
    linha = linha.strip()
    
    if linha.startswith('#') or linha == '':
        return None
    
    # Imprimir
    if linha.startswith('imprimir('):
        match = re.search(r'imprimir\((.+)\)', linha)
        if match:
            expr = match.group(1).strip()
            valor = avaliar_expressao(expr, variaveis, funcoes)
            print(valor)
            return valor
    
    # Variável
    elif linha.startswith('variavel '):
        parte = linha.replace('variavel ', '')
        
        # Remover tipo se existir (inteiro, decimal, texto, booleano)
        partes = parte.split(' ')
        if partes[0] in ['inteiro', 'decimal', 'texto', 'booleano']:
            parte = ' '.join(partes[1:])
        
        if '=' in parte:
            nome, valor = parte.split('=', 1)
            nome = nome.strip()
            valor = avaliar_expressao(valor.strip(), variaveis, funcoes)
            variaveis[nome] = valor
    
    return None


def avaliar_expressao(expr, variaveis, funcoes):
    """Avalia uma expressão"""
    
    expr = expr.strip()
    
    # String
    if expr.startswith('"') and expr.endswith('"'):
        return expr[1:-1]
    
    # Concatenação com +
    if '+' in expr and '"' in expr:
        partes = expr.split('+')
        resultado = ''
        for parte in partes:
            parte = parte.strip()
            if parte in variaveis:
                resultado += str(variaveis[parte])
            elif parte.startswith('"') and parte.endswith('"'):
                resultado += parte[1:-1]
            elif parte.isdigit():
                resultado += parte
            elif parte.startswith('texto('):
                arg = parte[6:-1].strip()
                if arg in variaveis:
                    resultado += str(variaveis[arg])
                else:
                    resultado += arg
            else:
                resultado += parte
        return resultado
    
    # Conversão texto()
    if expr.startswith('texto('):
        arg = expr[5:-1].strip()
        if arg in variaveis:
            return str(variaveis[arg])
        if arg.isdigit():
            return arg
        return arg
    
    # Operações matemáticas simples
    if '+' in expr:
        partes = expr.split('+')
        try:
            valores = []
            for p in partes:
                p = p.strip()
                if p in variaveis:
                    valores.append(variaveis[p])
                elif p.isdigit():
                    valores.append(int(p))
            if valores:
                return sum(valores)
        except:
            pass
    
    # Variável
    if expr in variaveis:
        return variaveis[expr]
    
    # Número
    if expr.isdigit():
        return int(expr)
    
    if expr.replace('.', '').replace('-', '').isdigit():
        return float(expr)
    
    # Booleanos
    if expr == 'verdadeiro':
        return True
    if expr == 'falso':
        return False
    
    return expr


if __name__ == '__main__':
    if len(sys.argv) > 1:
        with open(sys.argv[1], 'r') as f:
            codigo = f.read()
        executar(codigo)
    else:
        print("Uso: python executor.py arquivo.agx")
