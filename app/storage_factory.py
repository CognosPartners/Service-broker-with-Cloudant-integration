"""
Storage factory - choose between in-memory and Cloudant storage
"""
import os
import logging

logger = logging.getLogger(__name__)


def get_storage():
    """
    Get the appropriate storage backend based on environment
    
    Environment variables:
    - USE_CLOUDANT: Set to 'true' to use Cloudant storage (default: false)
    - CLOUDANT_URL: Cloudant instance URL
    - CLOUDANT_API_KEY: IBM Cloud API key (preferred)
    - CLOUDANT_USERNAME: Cloudant username (legacy)
    - CLOUDANT_PASSWORD: Cloudant password (legacy)
    - CLOUDANT_DB_NAME: Database name (default: service-broker)
    """
    use_cloudant = os.environ.get('USE_CLOUDANT', 'false').lower() == 'true'
    
    if use_cloudant:
        logger.info("Initializing Cloudant storage backend...")
        from app.cloudant_storage import CloudantStorage
        return CloudantStorage()
    else:
        logger.info("Using in-memory storage (data will not persist across restarts)")
        from app.storage import instance_storage
        return instance_storage
