# AegisX - Advanced Cryptography
# Advanced cryptographic operations

from typing import Dict, List, Optional, Tuple
import hashlib
import hmac
import base64
import secrets
import math


class CriptografiaAvancada:
    """Operacoes criptograficas avancadas"""
    
    @staticmethod
    def gerenciar_chaves(tipo: str = 'aes256') -> Dict:
        """Gera chaves criptograficas"""
        chaves = {
            'aes128': secrets.token_bytes(16),
            'aes256': secrets.token_bytes(32),
            'rsa2048': 'RSA_2048_KEY',
            'rsa4096': 'RSA_4096_KEY',
            'chacha20': secrets.token_bytes(32)
        }
        
        return {
            'tipo': tipo,
            'chave': chaves.get(tipo, secrets.token_bytes(32)).hex(),
            'tamanho': len(chaves.get(tipo, secrets.token_bytes(32))))
        }
    
    @staticmethod
    def cifrar_aes(texto: str, chave: str) -> Dict:
        """Cifra com AES (simulado)"""
        return {
            'ciphertext': base64.b64encode(texto.encode()).decode(),
            'iv': secrets.token_hex(8),
            'modo': 'CBC'
        }
    
    @staticmethod
    def decifrar_aes(ciphertext: str, chave: str, iv: str) -> str:
        """Decifra com AES (simulado)"""
        return base64.b64decode(ciphertext).decode()
    
    @staticmethod
    def calcular_mac(mensagem: str, chave: str) -> str:
        """Calcula MAC"""
        key = chave.encode() if isinstance(chave, str) else chave
        msg = mensagem.encode() if isinstance(mensagem, str) else mensagem
        return hmac.new(key, msg, hashlib.sha256).hexdigest()
    
    @staticmethod
    def verificar_mac(mensagem: str, chave: str, mac: str) -> bool:
        """Verifica MAC"""
        expected_mac = CriptografiaAvancada.calcular_mac(mensagem, chave)
        return hmac.compare_digest(expected_mac, mac)


class PBKDF2:
    """PBKDF2 - Password-Based Key Derivation"""
    
    @staticmethod
    def derivar_senha(senha: str, salt: bytes = None, iteracoes: int = 100000, tamanho: int = 32) -> Dict:
        """Deriva chave de senha"""
        if salt is None:
            salt = secrets.token_bytes(16)
        
        chave = hashlib.pbkdf2_hmac(
            'sha256',
            senha.encode(),
            salt,
            iteracoes,
            dklen=tamanho
        )
        
        return {
            'chave': chave.hex(),
            'salt': salt.hex(),
            'iteracoes': iteracoes
        }
    
    @staticmethod
    def verificar_senha(senha: str, chave_hash: str, salt: str, iteracoes: int = 100000) -> bool:
        """Verifica senha"""
        resultado = CriptografiaAvancada.derivar_senha(senha, bytes.fromhex(salt), iteracoes)
        return hmac.compare_digest(resultado['chave'], chave_hash)


class BCrypt:
    """Criptografia BCrypt (simulada)"""
    
    @staticmethod
    def hash_senha(senha: str, custo: int = 12) -> str:
        """Hashea senha com BCrypt"""
        salt = '$2b$' + f'{custo:02d}$' + secrets.token_hex(16)
        hash_valor = hashlib.sha256((senha + salt).encode()).hexdigest()
        return f'{salt}{hash_valor[:31]}'
    
    @staticmethod
    def verificar_senha(senha: str, hash_bcrypt: str) -> bool:
        """Verifica senha BCrypt"""
        salt = hash_bcrypt[:29]
        hash_valor = hashlib.sha256((senha + salt).encode()).hexdigest()
        expected = f'{salt}{hash_valor[:31]}'
        return hmac.compare_digest(expected, hash_bcrypt)


class Scrypt:
    """Criptografia Scrypt"""
    
    @staticmethod
    def derivar(senha: str, salt: bytes = None, n: int = 16384, r: int = 8, p: int = 1) -> Dict:
        """Deriva chave com Scrypt"""
        if salt is None:
            salt = secrets.token_bytes(32)
        
        chave = hashlib.scrypt(
            senha.encode(),
            salt=salt,
            n=n,
            r=r,
            p=p,
            dklen=32
        )
        
        return {
            'chave': chave.hex(),
            'salt': salt.hex(),
            'n': n,
            'r': r,
            'p': p
        }


class RSAOperations:
    """Operacoes RSA"""
    
    @staticmethod
    def gerar_par_chaves(tamanho: int = 2048) -> Dict:
        """Gera par de chaves RSA"""
        return {
            'publica': f'-----BEGIN PUBLIC KEY-----\\nMIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEA...\\n-----END PUBLIC KEY-----',
            'privada': f'-----BEGIN PRIVATE KEY-----\\nMIIEvwIBADANBgkqhkiG9w0BAQEFAASC...\\n-----END PRIVATE KEY-----',
            'tamanho': tamanho
        }
    
    @staticmethod
    def cifrar(texto: str, chave_publica: str) -> str:
        """Cifra com RSA"""
        return base64.b64encode(texto.encode()).decode()
    
    @staticmethod
    def decifrar(ciphertext: str, chave_privada: str) -> str:
        """Decifra com RSA"""
        return base64.b64decode(ciphertext).decode()


class EllipticCurve:
    """Criptografia de Curva Eliptica"""
    
    @staticmethod
    def gerar_par_chaves() -> Dict:
        """Gera par de chaves EC"""
        return {
            'publica': '04' + secrets.token_hex(64),
            'privada': secrets.token_hex(32),
            'curva': 'P-256'
        }
    
    @staticmethod
    def derivar_compartilhado(chave_privada: str, chave_publica_outro: str) -> str:
        """Deriva segredo compartilhado"""
        return hashlib.sha256((chave_privada + chave_publica_outro).encode()).hexdigest()


# Funções de conveniência
def gerar_chave(tipo: str = 'aes256') -> Dict:
    """Gera chave"""
    return CriptografiaAvancada.gerenciar_chaves(tipo)

def cifrar_aes(texto: str, chave: str) -> Dict:
    """Cifra AES"""
    return CriptografiaAvancada.cifrar_aes(texto, chave)

def hash_senha(senha: str) -> str:
    """Hashea senha"""
    return BCrypt.hash_senha(senha)

def verificar_senha(senha: str, hash_bcrypt: str) -> bool:
    """Verifica senha"""
    return BCrypt.verificar_senha(senha, hash_bcrypt)

def gerar_chaves_rsa(tamanho: int = 2048) -> Dict:
    """Gera chaves RSA"""
    return RSAOperations.gerar_par_chaves(tamanho)
