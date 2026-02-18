"""
Authentication utilities for the Service Broker
"""
import base64
from functools import wraps
from flask import request
from app.errors import UnauthorizedError


def require_auth(f):
    """Decorator to require HTTP Basic Auth on endpoints"""
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        
        if not auth:
            raise UnauthorizedError('Missing authentication')
        
        from app.config import Config
        
        if auth.username != Config.BROKER_USERNAME or auth.password != Config.BROKER_PASSWORD:
            raise UnauthorizedError('Invalid credentials')
        
        return f(*args, **kwargs)
    
    return decorated


def check_api_version(f):
    """Decorator to validate the OSB API version header"""
    @wraps(f)
    def decorated(*args, **kwargs):
        from app.config import Config
        
        version = request.headers.get('X-Broker-Api-Version')
        
        if not version:
            raise BadRequestError('Missing X-Broker-Api-Version header')
        
        if version != Config.OSB_API_VERSION:
            return {
                'description': f'Incompatible OSB version. Expected {Config.OSB_API_VERSION}, got {version}'
            }, 412
        
        return f(*args, **kwargs)
    
    return decorated


def get_originating_identity():
    """Extract and decode the X-Broker-API-Originating-Identity header"""
    identity_header = request.headers.get('X-Broker-API-Originating-Identity')
    
    if not identity_header:
        return None
    
    try:
        parts = identity_header.split(' ', 1)
        if len(parts) != 2:
            return None
        
        realm, encoded_identity = parts
        decoded_identity = base64.b64decode(encoded_identity).decode('utf-8')
        return {
            'realm': realm,
            'identity': decoded_identity
        }
    except Exception:
        return None


from app.errors import BadRequestError
