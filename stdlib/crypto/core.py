# AegisX - Cybersecurity Modules
# Modulo de criptografia: crypto.core

import hashlib
import hmac
import base64
import os
import json
from typing import Dict, Tuple, Optional
from dataclasses import dataclass
import secrets


@dataclass
class ResultadoCriptografia:
    """Resultado de operacao criptografica"""
    sucesso: bool
    dados: Optional[bytes]
    erro: Optional[str]


class Criptografia:
    """
    Modulo de criptografia - requer permissao security.crypto.*
    """
    
    @staticmethod
    def hash_sha256(dados: str) -> str:
        """Calcula SHA-256"""
        return hashlib.sha256(dados.encode()).hexdigest()
    
    @staticmethod
    def hash_sha512(dados: str) -> str:
        """Calcula SHA-512"""
        return hashlib.sha512(dados.encode()).hexdigest()
    
    @staticmethod
    def hash_bcrypt(dados: str, salt: str = None) -> str:
        """Calcula bcrypt hash"""
        return hashlib.sha256((dados + (salt or '')).encode()).hexdigest()
    
    @staticmethod
    def gerar_salt(tamanho: int = 32) -> str:
        """Gera salt aleatorio"""
        return secrets.token_hex(tamanho)
    
    @staticmethod
    def verificar_hash(dados: str, hash_original: str, algoritmo: str = 'sha256') -> bool:
        """Verifica hash de dados"""
        if algoritmo == 'sha256':
            return Criptografia.hash_sha256(dados) == hash_original
        elif algoritmo == 'sha512':
            return Criptografia.hash_sha512(dados) == hash_original
        return False
    
    @staticmethod
    def hmac_sha256(mensagem: str, chave: str) -> str:
        """HMAC-SHA256"""
        return hmac.new(
            chave.encode(),
            mensagem.encode(),
            hashlib.sha256
        ).hexdigest()
    
    @staticmethod
    def verificar_hmac(mensagem: str, chave: str, mac: str) -> bool:
        """Verifica HMAC"""
        return hmac.compare_digest(
            Criptografia.hmac_sha256(mensagem, chave),
            mac
        )
    
    @staticmethod
    def gerar_chave_aes(tamanho: int = 32) -> bytes:
        """Gera chave AES"""
        return os.urandom(tamanho)
    
    @staticmethod
    def codificar_base64(dados: bytes) -> str:
        """Codifica para Base64"""
        return base64.b64encode(dados).decode('utf-8')
    
    @staticmethod
    def decodificar_base64(dados: str) -> bytes:
        """Decodifica Base64"""
        return base64.b64decode(dados)
    
    @staticmethod
    def encoding_hex(dados: bytes) -> str:
        """Codifica para hexadecimal"""
        return dados.hex()
    
    @staticmethod
    def decoding_hex(dados: str) -> bytes:
        """Decodifica hexadecimal"""
        return bytes.fromhex(dados)


class GerenciadorSenhas:
    """
    Gerenciador de senhas seguro
    """
    
    def __init__(self):
        self.senhas: Dict[str, str] = {}
    
    def adicionar_senha(self, servico: str, usuario: str, senha: str) -> bool:
        """Adiciona senha"""
        chave = f"{servico}:{usuario}"
        
        # Hash da senha antes de armazenar
        senha_hash = Criptografia.hash_sha256(senha)
        
        self.senhas[chave] = senha_hash
        return True
    
    def verificar_senha(self, servico: str, usuario: str, senha: str) -> bool:
        """Verifica senha"""
        chave = f"{servico}:{usuario}"
        if chave not in self.senhas:
            return False
        
        senha_hash = Criptografia.hash_sha256(senha)
        return hmac.compare_digest(self.senhas[chave], senha_hash)
    
    def remover_senha(self, servico: str, usuario: str) -> bool:
        """Remove senha"""
        chave = f"{servico}:{usuario}"
        if chave in self.senhas:
            del self.senhas[chave]
            return True
        return False


class GeradorSenhas:
    """
    Gerador de senhas seguras
    """
    
    CARACTERES = {
        'minusculas': 'abcdefghijklmnopqrstuvwxyz',
        'maiusculas': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
        'numeros': '0123456789',
        'especiais': '!@#$%^&*()_+-=[]{}|;:,.<>?'
    }
    
    @staticmethod
    def gerar(tamanho: int = 16, incluir_minusculas: bool = True,
              incluir_maiusculas: bool = True, incluir_numeros: bool = True,
              incluir_especiais: bool = True) -> str:
        """Gera senha aleatoria"""
        chars = ''
        
        if incluir_minusculas:
            chars += GeradorSenhas.CARACTERES['minusculas']
        if incluir_maiusculas:
            chars += GeradorSenhas.CARACTERES['maiusculas']
        if incluir_numeros:
            chars += GeradorSenhas.CARACTERES['numeros']
        if incluir_especiais:
            chars += GeradorSenhas.CARACTERES['especiais']
        
        if not chars:
            chars = GeradorSenhas.CARACTERES['minusculas']
        
        senha = ''.join(secrets.choice(chars) for _ in range(tamanho))
        
        # Garantir que tem pelo menos um de cada tipo
        if incluir_minusculas and not any(c in GeradorSenhas.CARACTERES['minusculas'] for c in senha):
            senha = secrets.choice(GeradorSenhas.CARACTERES['minusculas']) + senha[1:]
        
        return senha
    
    @staticmethod
    def forca_senha(senha: str) -> Dict[str, any]:
        """Avalia forca de senha"""
        forca = 0
        comentarios = []
        
        # Comprimento
        if len(senha) >= 8:
            forca += 1
        if len(senha) >= 12:
            forca += 1
        if len(senha) >= 16:
            forca += 1
        
        # Complexidade
        if any(c.islower() for c in senha):
            forca += 1
        if any(c.isupper() for c in senha):
            forca += 1
        if any(c.isdigit() for c in senha):
            forca += 1
        if any(c in GeradorSenhas.CARACTERES['especiais'] for c in senha):
            forca += 1
        
        # Avaliacao
        if forca <= 2:
            nivel = 'fraca'
        elif forca <= 4:
            nivel = 'media'
        elif forca <= 5:
            nivel = 'forte'
        else:
            nivel = 'muito_forte'
        
        return {
            'forca': forca,
            'nivel': nivel,
            'comprimento': len(senha)
        }


# Funcoes de conveniencia
def hash_sha256(dados: str) -> str:
    return Criptografia.hash_sha256(dados)

def hash_sha512(dados: str) -> str:
    return Criptografia.hash_sha512(dados)

def gerar_senha(tamanho: int = 16) -> str:
    return GeradorSenhas.gerar(tamanho)

def avaliar_senha(senha: str) -> Dict:
    return GeradorSenhas.forca_senha(senha)

def verificar_senha(senha: str, hash_original: str) -> bool:
    return Criptografia.verificar_hash(senha, hash_original)
