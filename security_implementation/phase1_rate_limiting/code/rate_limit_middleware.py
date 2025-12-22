"""
Rate Limiting Middleware
Implements rate limiting for API endpoints to prevent abuse and brute force attacks
"""
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

# Create limiter instance
# Uses in-memory storage by default (can switch to Redis for distributed systems)
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000/hour"],  # Default limit for all endpoints
    storage_uri="memory://"  # Use in-memory storage
    # For Redis: storage_uri="redis://localhost:6379"
)

def get_user_id(request: Request) -> str:
    """
    Get user ID from request for user-based rate limiting
    Falls back to IP address if user not authenticated
    """
    # Try to get user from token
    token = request.cookies.get("access_token")
    if not token:
        # Try Authorization header
        auth_header = request.headers.get("Authorization", "")
        if auth_header.startswith("Bearer "):
            token = auth_header.replace("Bearer ", "")
    
    if token:
        try:
            from app.services.auth_service import verify_token
            payload = verify_token(token)
            if payload and payload.get("sub"):
                return f"user:{payload.get('sub')}"
        except Exception as e:
            logger.debug(f"Could not get user from token: {e}")
    
    # Fallback to IP address
    return get_remote_address(request)

# Rate limit configurations
# Format: "count/period" where period can be: second, minute, hour, day
RATE_LIMITS = {
    "login": "5/15minutes",           # 5 login attempts per 15 minutes
    "register": "3/hour",              # 3 registrations per hour
    "password_reset": "3/hour",        # 3 password reset requests per hour
    "api_default": "100/minute",       # 100 API requests per minute
    "file_upload": "10/hour",          # 10 file uploads per hour
    "csv_import": "5/hour",            # 5 CSV imports per hour
}

def create_rate_limit_response(request: Request, exc: RateLimitExceeded):
    """
    Custom rate limit exceeded response
    Returns user-friendly error message with retry information
    """
    retry_after = exc.retry_after if hasattr(exc, 'retry_after') else 60
    
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Rate limit exceeded. Please try again later.",
            "retry_after_seconds": retry_after,
            "error_code": "RATE_LIMIT_EXCEEDED"
        },
        headers={
            "Retry-After": str(retry_after),
            "X-RateLimit-Limit": str(exc.limit) if hasattr(exc, 'limit') else "unknown",
            "X-RateLimit-Remaining": "0"
        }
    )

def get_rate_limit_for_endpoint(endpoint_name: str) -> str:
    """
    Get rate limit configuration for a specific endpoint
    Returns default if endpoint not found
    """
    return RATE_LIMITS.get(endpoint_name, RATE_LIMITS["api_default"])

