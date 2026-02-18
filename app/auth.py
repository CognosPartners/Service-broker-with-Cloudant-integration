"""
Authentication utilities for the Service Broker
"""
import base64
import logging
from functools import wraps
from flask import request
from app.errors import UnauthorizedError

logger = logging.getLogger(__name__)


def _validate_bearer_token(token):
    """
    Validate Bearer token (CRN format).
    
    Expected format:
    crn:v1:bluemix:public:iam-identity::a/<account-id>::username:<iam-id>
    
    Returns True if valid, False otherwise.
    """
    if not token:
        return False
    
    # Basic CRN format validation
    if not token.startswith('crn:v1:bluemix:'):
        return False
    
    # Check for required CRN structure
    parts = token.split('::')
    if len(parts) < 3:
        return False
    
    # Validate last part contains username format
    if 'username:' not in token:
        return False
    
    logger.info(f'Bearer token validated: {token[:50]}...')
    return True


def _validate_basic_auth(auth):
    """Validate Basic Auth credentials against config."""
    from app.config import Config
    
    if not auth:
        return False
    
    if auth.username != Config.BROKER_USERNAME or auth.password != Config.BROKER_PASSWORD:
        return False
    
    logger.info(f'Basic auth validated for user: {auth.username}')
    return True


def require_auth(f):
    """
    Decorator to require authentication on endpoints.
    Supports both:
    1. Bearer token (CRN format) - Recommended for production
    2. HTTP Basic Auth - For backward compatibility
    
    Bearer token should be passed as:
    Authorization: Bearer crn:v1:bluemix:public:iam-identity::a/<account-id>::username:<iam-id>
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization', '')
        
        # Try Bearer token authentication first
        if auth_header.startswith('Bearer '):
            token = auth_header[7:]  # Remove 'Bearer ' prefix
            if _validate_bearer_token(token):
                logger.debug('Request authenticated via Bearer token')
                return f(*args, **kwargs)
            else:
                raise UnauthorizedError('Invalid Bearer token format (expected CRN)')
        
        # Fall back to Basic Auth
        auth = request.authorization
        if _validate_basic_auth(auth):
            logger.debug('Request authenticated via Basic Auth')
            return f(*args, **kwargs)
        
        # No valid authentication provided
        raise UnauthorizedError('Missing or invalid authentication. Use Bearer <CRN> or Basic auth.')
    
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
