"""
Configuration for the Service Broker
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Base configuration"""
    # Flask
    DEBUG = False
    TESTING = False
    
    # Broker credentials
    BROKER_USERNAME = os.environ.get('BROKER_USERNAME', 'username')
    BROKER_PASSWORD = os.environ.get('BROKER_PASSWORD', 'password')
    
    # API Version
    OSB_API_VERSION = '2.12'
    
    # Service configuration
    SERVICE_ID = os.environ.get('SERVICE_ID', 'service-guid-here')
    SERVICE_NAME = os.environ.get('SERVICE_NAME', 'example-service')
    SERVICE_DESCRIPTION = os.environ.get('SERVICE_DESCRIPTION', 'Example Service Broker')
    
    # Plan configuration
    PLAN_ID = os.environ.get('PLAN_ID', 'plan-guid-here')
    PLAN_NAME = os.environ.get('PLAN_NAME', 'standard')
    PLAN_DESCRIPTION = os.environ.get('PLAN_DESCRIPTION', 'Standard Plan')
    
    # Feature flags
    SUPPORT_ASYNC = True
    SUPPORT_BINDING = True
    PLAN_UPDATEABLE = False


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    BROKER_USERNAME = 'user'
    BROKER_PASSWORD = 'pass'


class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    BROKER_USERNAME = 'test_user'
    BROKER_PASSWORD = 'test_password'


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
