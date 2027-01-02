# AegisX - Secure Encoder
# Secure encoding utilities

from typing import Dict, List, Optional
import base64
import binascii
import html
import urllib.parse


class SecureEncoder:
    """
    Codificador seguro
    Codifica dados de forma segura
    """
    
    @staticmethod
    def encode_base64(dados: bytes) -> str:
        """Codifica para Base64"""
        return base64.b64encode(dados).decode('utf-8')
    
    @staticmethod
    def decode_base64(dados: str) -> bytes:
        """Decodifica Base64"""
        return base64.b64decode(dados)
    
    @staticmethod
    def encode_base32(dados: bytes) -> str:
        """Codifica para Base32"""
        return base64.b32encode(dados).decode('utf-8')
    
    @staticmethod
    def decode_base32(dados: str) -> bytes:
        """Decodifica Base32"""
        return base64.b32decode(dados)
    
    @staticmethod
    def encode_base16(dados: bytes) -> str:
        """Codifica para Base16 (Hex)"""
        return base64.b16encode(dados).decode('utf-8')
    
    @staticmethod
    def decode_base16(dados: str) -> bytes:
        """Decodifica Base16"""
        return base64.b16decode(dados)
    
    @staticmethod
    def encode_url(dados: str) -> str:
        """Codifica URL"""
        return urllib.parse.quote(dados, safe='')
    
    @staticmethod
    def decode_url(dados: str) -> str:
        """Decodifica URL"""
        return urllib.parse.unquote(dados)
    
    @staticmethod
    def encode_html(dados: str) -> str:
        """Codifica HTML entities"""
        return html.escape(dados)
    
    @staticmethod
    def decode_html(dados: str) -> str:
        """Decodifica HTML entities"""
        return html.unescape(dados)
    
    @staticmethod
    def encode_hex(dados: bytes) -> str:
        """Codifica para Hexadecimal"""
        return dados.hex()
    
    @staticmethod
    def decode_hex(dados: str) -> bytes:
        """Decodifica Hexadecimal"""
        return bytes.fromhex(dados)
    
    @staticmethod
    def encode_rot13(dados: str) -> str:
        """Codifica ROT13"""
        import codecs
        return codecs.encode(dados, 'rot_13')
    
    @staticmethod
    def encode_binary(dados: bytes) -> str:
        """Codifica para Binario"""
        return ''.join(format(byte, '08b') for byte in dados)
    
    @staticmethod
    def decode_binary(dados: str) -> bytes:
        """Decodifica Binario"""
        return int(dados, 2).to_bytes(len(dados) // 8, byteorder='big')
    
    @staticmethod
    def encode_unicode(dados: str) -> str:
        """Codifica para Unicode escape"""
        return dados.encode('unicode_escape').decode('utf-8')
    
    @staticmethod
    def decode_unicode(dados: str) -> str:
        """Decodifica Unicode escape"""
        return dados.encode('utf-8').decode('unicode_escape')


class SecureDecoder:
    """
    Decodificador seguro
    Decodifica dados de forma segura
    """
    
    @staticmethod
    def decode_base64(dados: str) -> bytes:
        """Decodifica Base64"""
        return SecureEncoder.decode_base64(dados)
    
    @staticmethod
    def decode_base32(dados: str) -> bytes:
        """Decodifica Base32"""
        return SecureEncoder.decode_base32(dados)
    
    @staticmethod
    def decode_base16(dados: str) -> bytes:
        """Decodifica Base16"""
        return SecureEncoder.decode_base16(dados)
    
    @staticmethod
    def decode_url(dados: str) -> str:
        """Decodifica URL"""
        return SecureEncoder.decode_url(dados)
    
    @staticmethod
    def decode_html(dados: str) -> str:
        """Decodifica HTML"""
        return SecureEncoder.decode_html(dados)
    
    @staticmethod
    def decode_hex(dados: str) -> bytes:
        """Decodifica Hex"""
        return SecureEncoder.decode_hex(dados)


class EncodingDetector:
    """Detetor de codificacao"""
    
    @staticmethod
    def detectar(dados: str) -> str:
        """Deteta codificacao"""
        import chardet
        
        if isinstance(dados, str):
            dados = dados.encode()
        
        resultado = chardet.detect(dados)
        return resultado.get('encoding', 'utf-8')


# Funções de conveniência
def encode_base64(dados: bytes) -> str:
    """Codifica Base64"""
    return SecureEncoder.encode_base64(dados)

def decode_base64(dados: str) -> bytes:
    """Decodifica Base64"""
    return SecureEncoder.decode_base64(dados)

def encode_hex(dados: bytes) -> str:
    """Codifica Hex"""
    return SecureEncoder.encode_hex(dados)

def decode_hex(dados: str) -> bytes:
    """Decodifica Hex"""
    return SecureEncoder.decode_hex(dados)

def encode_html(dados: str) -> str:
    """Codifica HTML"""
    return SecureEncoder.encode_html(dados)

def decode_html(dados: str) -> str:
    """Decodifica HTML"""
    return SecureEncoder.decode_html(dados)
