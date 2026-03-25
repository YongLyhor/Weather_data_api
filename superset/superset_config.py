import os
from superset.security import SupersetSecurityManager

# Superset configuration
SECRET_KEY = 'super-secret-superset-key-2026'

# JWT Configuration for async queries
JWT_SECRET_KEY = 'jwt-secret-key-for-async-queries-2026-must-be-at-least-32-bytes-long'

# Database configuration for Superset metadata - Using SQLite with writable path
SQLALCHEMY_DATABASE_URI = 'sqlite:////tmp/superset.db'

# Cache configuration
CACHE_CONFIG = {
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': 300
}

# Feature flags
FEATURE_FLAGS = {
    "ALERT_REPORTS": True,
    "DASHBOARD_NATIVE_FILTERS": True,
    "DASHBOARD_CROSS_FILTERS": True,
    "GLOBAL_ASYNC_QUERIES": False,  # Disable async queries to avoid JWT issues
}

# Custom security manager
class CustomSecurityManager(SupersetSecurityManager):
    pass

CUSTOM_SECURITY_MANAGER = CustomSecurityManager

# Upload configuration
UPLOAD_FOLDER = '/app/superset_home/uploads/'

# Results backend for async queries
RESULTS_BACKEND = {
    'cache_type': 'SimpleCache',
    'cache_default_timeout': 300,
}

# Enable CORS if needed
ENABLE_CORS = True
CORS_OPTIONS = {
    'supports_credentials': True,
    'allow_headers': ['*'],
    'resources': ['*'],
    'origins': ['*']
}

# Time zone
DEFAULT_TIME_ZONE = 'UTC'

# Row limit
ROW_LIMIT = 5000