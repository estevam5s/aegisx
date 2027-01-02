# AegisX - JWT Handler
# JSON Web Token utilities

from typing import Dict, List, Optional, Any
import base64
import json
import hashlib
import hmac
import time


class JWTHandler:
    """
    Manipulador de JWT
    Cria, valida e decodifica tokens JWT
    """
    
    def __init__(self, secret: str = 'secret_key'):
        self.secret = secret
        self.algorithm = 'HS256'
    
    def criar_token(self, payload: Dict, expiracao: int = 3600) -> str:
        """Cria token JWT"""
        header = {
            'alg': self.algorithm,
            'typ': 'JWT'
        }
        
        payload_copy = payload.copy()
        payload_copy['exp'] = int(time.time()) + expiracao
        payload_copy['iat'] = int(time.time())
        
        header_encoded = self._base64url_encode(json.dumps(header))
        payload_encoded = self._base64url_encode(json.dumps(payload_copy))
        
        signature = self._sign(f"{header_encoded}.{payload_encoded}")
        
        return f"{header_encoded}.{payload_encoded}.{signature}"
    
    def decodificar_token(self, token: str) -> Dict:
        """Decodifica token JWT"""
        partes = token.split('.')
        
        if len(partes) != 3:
            raise ValueError("Token invalido")
        
        header_encoded, payload_encoded, signature = partes
        
        header = json.loads(self._base64url_decode(header_encoded))
        payload = json.loads(self._base64url_decode(payload_encoded))
        
        if 'exp' in payload and payload['exp'] < int(time.time()):
            raise ValueError("Token expirado")
        
        return payload
    
    def verificar_token(self, token: str) -> bool:
        """Verifica token JWT"""
        try:
            partes = token.split('.')
            if len(partes) != 3:
                return False
            
            header_encoded, payload_encoded, signature = partes
            
            expected_signature = self._sign(f"{header_encoded}.{payload_encoded}")
            
            return hmac.compare_digest(signature, expected_signature)
        except:
            return False
    
    def extrair_claims(self, token: str) -> Dict:
        """Extrai claims do token"""
        return self.decodificar_token(token)
    
    def _base64url_encode(self, data: str) -> str:
        """Codifica Base64URL"""
        return base64.urlsafe_b64encode(data.encode()).decode().rstrip('=')
    
    def _base64url_decode(self, data: str) -> str:
        """Decodifica Base64URL"""
        padding = 4 - len(data) % 4
        if padding != 4:
            data += '=' * padding
        return base64.urlsafe_b64decode(data).decode()
    
    def _sign(self, data: str) -> str:
        """Assina dados"""
        signature = hmac.new(
            self.secret.encode(),
            data.encode(),
            hashlib.sha256
        ).digest()
        return self._base64url_encode(signature.hex())


class JWTCreator:
    """Criador simplificado de JWT"""
    
    @staticmethod
    def criar(payload: Dict, secret: str = 'secret', expiracao: int = 3600) -> str:
        """Cria token"""
        handler = JWTHandler(secret)
        return handler.criar_token(payload, expiracao)
    
    @staticmethod
    def decodificar(token: str, secret: str = 'secret') -> Dict:
        """Decodifica token"""
        handler = JWTHandler(secret)
        return handler.decodificar_token(token)
    
    @staticmethod
    def verificar(token: str, secret: str = 'secret') -> bool:
        """Verifica token"""
        handler = JWTHandler(secret)
        return handler.verificar_token(token)


# Funções de conveniência
def criar_jwt(payload: Dict, secret: str = 'secret') -> str:
    """Cria JWT"""
    return JWTCreator.criar(payload, secret)

def decodificar_jwt(token: str, secret: str = 'secret') -> Dict:
    """Decodifica JWT"""
    return JWTCreator.decodificar(token, secret)

def verificar_jwt(token: str, secret: str = 'secret') -> bool:
    """Verifica JWT"""
    return JWTCreator.verificar(token, secret)
