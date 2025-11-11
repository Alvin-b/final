import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'jwt-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # MikroTik Configuration
    MIKROTIK_HOST = os.environ.get('MIKROTIK_HOST', '192.168.1.1')
    MIKROTIK_USER = os.environ.get('MIKROTIK_USER', 'admin')
    MIKROTIK_PASSWORD = os.environ.get('MIKROTIK_PASSWORD', 'password')
    MIKROTIK_PORT = int(os.environ.get('MIKROTIK_PORT', 8728))

    # Daraja Configuration
    DARAJA_CONSUMER_KEY = os.environ.get('DARAJA_CONSUMER_KEY', '')
    DARAJA_CONSUMER_SECRET = os.environ.get('DARAJA_CONSUMER_SECRET', '')
    DARAJA_BUSINESS_SHORT_CODE = os.environ.get('DARAJA_BUSINESS_SHORT_CODE', '')
    DARAJA_PASSKEY = os.environ.get('DARAJA_PASSKEY', '')
    DARAJA_CALLBACK_URL = os.environ.get('DARAJA_CALLBACK_URL', 'http://localhost:5000/api/payments/callback')
    DARAJA_INITIATOR_NAME = os.environ.get('DARAJA_INITIATOR_NAME', '')
    DARAJA_SECURITY_CREDENTIAL = os.environ.get('DARAJA_SECURITY_CREDENTIAL', '')
    DARAJA_B2C_RESULT_URL = os.environ.get('DARAJA_B2C_RESULT_URL', '')
    DARAJA_B2C_TIMEOUT_URL = os.environ.get('DARAJA_B2C_TIMEOUT_URL', '')
    DARAJA_C2B_CONFIRMATION_URL = os.environ.get('DARAJA_C2B_CONFIRMATION_URL', '')
    DARAJA_C2B_VALIDATION_URL = os.environ.get('DARAJA_C2B_VALIDATION_URL', '')
    DARAJA_C2B_COMMAND_ID = os.environ.get('DARAJA_C2B_COMMAND_ID', 'CustomerPayBillOnline')

    # RADIUS Configuration
    RADIUS_SECRET = os.environ.get('RADIUS_SECRET', 'radiussecret')
    RADIUS_PORT = int(os.environ.get('RADIUS_PORT', 1812))
    RADIUS_ACCT_PORT = int(os.environ.get('RADIUS_ACCT_PORT', 1813))

class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        'DATABASE_URL',
        'sqlite:///wifi_management.db'
    )

class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
