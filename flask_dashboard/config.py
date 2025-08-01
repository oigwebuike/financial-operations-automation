"""
Flask Configuration Module
Manages environment variables and application settings
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Base configuration class"""
    
    # Flask Settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    # Stripe Configuration
    STRIPE_SECRET_KEY = os.environ.get('STRIPE_SECRET_KEY', 'demo_mode')
    STRIPE_PUBLISHABLE_KEY = os.environ.get('STRIPE_PUBLISHABLE_KEY', 'demo_mode')
    STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET')
    
    # Chargebee Configuration
    CHARGEBEE_API_KEY = os.environ.get('CHARGEBEE_API_KEY', 'demo_mode')
    CHARGEBEE_SITE_NAME = os.environ.get('CHARGEBEE_SITE_NAME', 'demo')
    
    # Database Configuration
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///financial_operations.db'
    
    # Cache Configuration
    REDIS_URL = os.environ.get('REDIS_URL', 'redis://localhost:6379')
    CACHE_TTL = int(os.environ.get('CACHE_TTL', 300))  # 5 minutes default
    
    # Notification Settings
    SLACK_WEBHOOK_URL = os.environ.get('SLACK_WEBHOOK_URL')
    SLACK_CHANNEL = os.environ.get('SLACK_CHANNEL', '#billing-alerts')
    EMAIL_SMTP_SERVER = os.environ.get('EMAIL_SMTP_SERVER')
    EMAIL_USERNAME = os.environ.get('EMAIL_USERNAME')
    EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')
    
    # External Services
    ZENDESK_DOMAIN = os.environ.get('ZENDESK_DOMAIN')
    ZENDESK_API_TOKEN = os.environ.get('ZENDESK_API_TOKEN')
    HUBSPOT_API_KEY = os.environ.get('HUBSPOT_API_KEY')
    
    # Make.com Integration
    MAKE_WEBHOOK_FAILED_PAYMENTS = os.environ.get('MAKE_WEBHOOK_FAILED_PAYMENTS')
    MAKE_WEBHOOK_CHURN_ALERTS = os.environ.get('MAKE_WEBHOOK_CHURN_ALERTS')
    
    # Demo Mode Settings
    DEMO_MODE = os.environ.get('DEMO_MODE', 'false').lower() == 'true'
    DEMO_CUSTOMER_COUNT = int(os.environ.get('DEMO_CUSTOMER_COUNT', 100))
    DEMO_MRR_BASE = float(os.environ.get('DEMO_MRR_BASE', 50000))
    
    # Security Settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', 'http://localhost:3000').split(',')
    API_RATE_LIMIT = int(os.environ.get('API_RATE_LIMIT', 100))
    
    # Logging Configuration
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
    LOG_FILE = os.environ.get('LOG_FILE', 'logs/financial_operations.log')
    
    # Feature Flags
    ENABLE_CSV_UPLOAD = os.environ.get('ENABLE_CSV_UPLOAD', 'true').lower() == 'true'
    ENABLE_REAL_TIME_UPDATES = os.environ.get('ENABLE_REAL_TIME_UPDATES', 'true').lower() == 'true'
    ENABLE_EMAIL_NOTIFICATIONS = os.environ.get('ENABLE_EMAIL_NOTIFICATIONS', 'true').lower() == 'true'
    ENABLE_CHURN_PREDICTION = os.environ.get('ENABLE_CHURN_PREDICTION', 'true').lower() == 'true'

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    TESTING = False

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DATABASE_URL = os.environ.get('TEST_DATABASE_URL') or 'sqlite:///test_financial_ops.db'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}