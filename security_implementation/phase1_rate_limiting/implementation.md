# Phase 1: Rate Limiting - Implementation Steps

**Status:** 🚀 In Progress

---

## Step 1: Install Dependencies

```bash
pip install slowapi
```

Add to `requirements.txt`:
```
slowapi==0.1.9
```

---

## Step 2: Create Rate Limiting Middleware

**File:** `app/middleware/rate_limit.py`

```python
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

# Create limiter instance
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000/hour"],  # Default limit
    storage_uri="memory://"  # Use in-memory storage (can switch to Redis)
)

def get_user_id(request: Request) -> str:
    """Get user ID from request for user-based rate limiting"""
    # Try to get user from token
    token = request.cookies.get("access_token")
    if token:
        try:
            from app.services.auth_service import verify_token
            payload = verify_token(token)
            if payload:
                return f"user:{payload.get('sub')}"
        except:
            pass
    
    # Fallback to IP
    return get_remote_address(request)

# Rate limit configurations
RATE_LIMITS = {
    "login": "5/15minutes",
    "register": "3/hour",
    "password_reset": "3/hour",
    "api_default": "100/minute",
    "file_upload": "10/hour",
}

def create_rate_limit_response(request: Request, exc: RateLimitExceeded):
    """Custom rate limit exceeded response"""
    return JSONResponse(
        status_code=429,
        content={
            "detail": "Rate limit exceeded. Please try again later.",
            "retry_after": exc.retry_after
        },
        headers={"Retry-After": str(exc.retry_after)}
    )
```

---

## Step 3: Update Main App

**File:** `app/main.py`

Add after app creation:
```python
from app.middleware.rate_limit import limiter, create_rate_limit_response
from slowapi.errors import RateLimitExceeded

# Add rate limiter to app
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, create_rate_limit_response)
```

---

## Step 4: Apply to Auth Endpoints

**File:** `app/controllers/auth_controller.py`

Add imports:
```python
from app.middleware.rate_limit import limiter, RATE_LIMITS
```

Apply to login:
```python
@router.post("/login", response_model=LoginResponse)
@limiter.limit(RATE_LIMITS["login"])
def login(login_data: LoginRequest, request: Request, db: Session = Depends(get_db)):
    ...
```

Apply to register:
```python
@router.post("/register", response_model=UserResponse)
@limiter.limit(RATE_LIMITS["register"])
def register(user_data: UserCreate, request: Request, db: Session = Depends(get_db)):
    ...
```

---

## Step 5: Apply to API Endpoints (Optional)

**File:** `app/controllers/customer_controller.py` (example)

```python
from app.middleware.rate_limit import limiter, RATE_LIMITS

@router.get("/", response_model=List[CustomerResponse])
@limiter.limit(RATE_LIMITS["api_default"])
def get_customers(...):
    ...
```

---

## Step 6: Redis-based Rate Limiting (Optional - Better Performance)

If using Redis (already in docker-compose):

**File:** `app/middleware/rate_limit.py`

```python
# Change storage_uri to Redis
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["1000/hour"],
    storage_uri="redis://localhost:6379"  # Use Redis
)
```

---

## Step 7: Testing

See `testing.md` for detailed testing procedures.

---

## 📝 Notes

1. Rate limits are per IP address by default
2. Can be configured per endpoint
3. Uses in-memory storage (can switch to Redis)
4. Returns 429 status code when limit exceeded
5. Includes Retry-After header

---

**Status:** Implementation in progress

