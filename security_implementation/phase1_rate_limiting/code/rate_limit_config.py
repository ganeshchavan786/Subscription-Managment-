"""
Rate Limit Configuration
Centralized configuration for all rate limits
"""
from typing import Dict

# Rate limit configurations
# Format: "count/period" where period can be: second, minute, hour, day
RATE_LIMIT_CONFIG: Dict[str, str] = {
    # Authentication endpoints
    "login": "5/15minutes",           # 5 login attempts per 15 minutes per IP
    "register": "3/hour",             # 3 registrations per hour per IP
    "password_reset": "3/hour",       # 3 password reset requests per hour per email
    "password_change": "5/hour",      # 5 password changes per hour per user
    
    # API endpoints
    "api_default": "100/minute",      # 100 API requests per minute per user/IP
    "api_read": "200/minute",         # 200 read requests per minute
    "api_write": "50/minute",         # 50 write requests per minute
    
    # File operations
    "file_upload": "10/hour",         # 10 file uploads per hour per user
    "csv_import": "5/hour",           # 5 CSV imports per hour per user
    "file_download": "50/hour",       # 50 file downloads per hour per user
    
    # Admin endpoints
    "admin_api": "200/minute",        # 200 admin API requests per minute
    "user_management": "20/hour",     # 20 user management operations per hour
    
    # Report generation
    "report_generation": "10/hour",   # 10 report generations per hour per user
}

# Rate limit storage configuration
RATE_LIMIT_STORAGE = {
    "type": "memory",  # Options: "memory", "redis"
    "redis_url": "redis://localhost:6379",  # Only used if type is "redis"
}

# Rate limit behavior
RATE_LIMIT_BEHAVIOR = {
    "enabled": True,                   # Enable/disable rate limiting globally
    "bypass_admin": False,             # Bypass rate limits for admin users
    "log_violations": True,            # Log rate limit violations
    "custom_error_message": True,      # Use custom error messages
}

def get_rate_limit(endpoint: str) -> str:
    """Get rate limit for an endpoint"""
    return RATE_LIMIT_CONFIG.get(endpoint, RATE_LIMIT_CONFIG["api_default"])

def is_rate_limiting_enabled() -> bool:
    """Check if rate limiting is enabled"""
    return RATE_LIMIT_BEHAVIOR["enabled"]

def should_bypass_for_admin() -> bool:
    """Check if rate limits should be bypassed for admin users"""
    return RATE_LIMIT_BEHAVIOR["bypass_admin"]

