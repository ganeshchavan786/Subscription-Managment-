# 🔐 Pending Security Features - Development Guide

**Project:** Subscription SaaS  
**Last Updated:** 2025-12-22  
**Status:** ⏳ Pending Implementation

---

## 📋 Overview

या document मध्ये सर्व pending security features ची list आहे जे future मध्ये implement करावे लागतील.

---

## 🚨 Priority 1: Critical Security Features

### 1. **Rate Limiting** ⏳
**Status:** Not Implemented  
**Priority:** 🔴 **HIGH** (Prevents brute force attacks)

#### **Why Needed:**
- Brute force login attacks prevent करण्यासाठी
- API abuse prevent करण्यासाठी
- DDoS attacks reduce करण्यासाठी
- Resource protection

#### **Implementation Plan:**

**Option A: Using `slowapi` (Recommended)**
```python
# Install: pip install slowapi

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to login endpoint
@router.post("/login")
@limiter.limit("5/minute")  # 5 attempts per minute
def login(...):
    ...
```

**Option B: Using Redis-based rate limiting**
```python
# Install: pip install redis

from redis import Redis
redis_client = Redis(host='localhost', port=6379)

def rate_limit(key: str, limit: int, window: int):
    # Implement sliding window or fixed window
    ...
```

#### **Recommended Limits:**
- **Login endpoint:** 5 attempts per 15 minutes per IP
- **Registration:** 3 attempts per hour per IP
- **Password reset:** 3 attempts per hour per email
- **API endpoints:** 100 requests per minute per user
- **File upload:** 10 uploads per hour per user

#### **Files to Create/Modify:**
- `app/middleware/rate_limit.py` - Rate limiting middleware
- `app/main.py` - Add rate limiter to app
- `app/controllers/auth_controller.py` - Apply to login/register
- `requirements.txt` - Add `slowapi` or `redis`

---

### 2. **Request Size Limits** ⏳
**Status:** Not Implemented  
**Priority:** 🟡 **MEDIUM** (Prevents DoS attacks)

#### **Why Needed:**
- Large file uploads prevent करण्यासाठी
- Memory exhaustion prevent करण्यासाठी
- DoS attacks prevent करण्यासाठी

#### **Implementation:**
```python
from fastapi import Request
from fastapi.exceptions import RequestValidationError

# In main.py
app.add_middleware(
    RequestSizeLimitMiddleware,
    max_size=10 * 1024 * 1024  # 10MB
)

# Or per endpoint
@router.post("/upload")
async def upload_file(request: Request):
    content_length = request.headers.get("content-length")
    if content_length and int(content_length) > 10 * 1024 * 1024:
        raise HTTPException(400, "File too large")
```

#### **Recommended Limits:**
- **CSV imports:** 5MB max
- **File uploads:** 10MB max
- **JSON payloads:** 1MB max
- **Form data:** 5MB max

#### **Files to Create/Modify:**
- `app/middleware/request_size_limit.py` - Size limit middleware
- `app/main.py` - Add middleware
- `app/controllers/import_controller.py` - Add file size checks

---

## 🛡️ Priority 2: Enhanced Security Features

### 3. **Two-Factor Authentication (2FA)** ⏳
**Status:** Not Implemented  
**Priority:** 🟡 **MEDIUM** (Enhanced security)

#### **Why Needed:**
- Additional security layer
- Account compromise prevent करण्यासाठी
- Compliance requirements (some industries)

#### **Implementation Plan:**

**Option A: TOTP (Time-based One-Time Password)**
```python
# Install: pip install pyotp qrcode

import pyotp
import qrcode

# Generate secret for user
secret = pyotp.random_base32()

# Generate QR code
totp = pyotp.TOTP(secret)
uri = totp.provisioning_uri(
    name=user.email,
    issuer_name="Subscription SaaS"
)
qr = qrcode.make(uri)

# Verify code
totp = pyotp.TOTP(user.totp_secret)
if totp.verify(code):
    # Login successful
```

**Option B: SMS-based 2FA**
```python
# Use Twilio or similar service
from twilio.rest import Client

# Send SMS code
client = Client(account_sid, auth_token)
message = client.messages.create(
    body=f"Your verification code: {code}",
    from_='+1234567890',
    to=user.phone
)
```

#### **Database Changes:**
```sql
ALTER TABLE users ADD COLUMN totp_secret VARCHAR(255);
ALTER TABLE users ADD COLUMN totp_enabled BOOLEAN DEFAULT FALSE;
ALTER TABLE users ADD COLUMN phone VARCHAR(20);  -- For SMS 2FA
```

#### **Files to Create/Modify:**
- `app/models/user.py` - Add 2FA fields
- `app/services/totp_service.py` - TOTP generation/verification
- `app/controllers/auth_controller.py` - Add 2FA check in login
- `app/controllers/user_controller.py` - Enable/disable 2FA
- `templates/profile.html` - 2FA setup UI
- `static/js/profile.js` - 2FA JavaScript

---

### 4. **CORS Configuration** ⏳
**Status:** Not Implemented  
**Priority:** 🟢 **LOW** (Only if API access needed)

#### **Why Needed:**
- If API needs to be accessed from different domains
- Frontend and backend on different domains
- Mobile app API access

#### **Implementation:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # React dev server
        "https://yourdomain.com",  # Production frontend
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    max_age=3600,
)
```

#### **Files to Modify:**
- `app/main.py` - Add CORS middleware

---

## 🔒 Priority 3: Additional Security Enhancements

### 5. **Account Lockout** ⏳
**Status:** Not Implemented  
**Priority:** 🟡 **MEDIUM**

#### **Why Needed:**
- After multiple failed login attempts, lock account
- Prevents brute force attacks
- Temporary lockout (15-30 minutes)

#### **Implementation:**
```python
# Add to User model
failed_login_attempts = Column(Integer, default=0)
account_locked_until = Column(DateTime, nullable=True)

# In login function
if user.failed_login_attempts >= 5:
    if user.account_locked_until and user.account_locked_until > datetime.utcnow():
        raise HTTPException(423, "Account locked. Try again later.")
    else:
        # Reset after lockout period
        user.failed_login_attempts = 0
        user.account_locked_until = None

# On failed login
user.failed_login_attempts += 1
if user.failed_login_attempts >= 5:
    user.account_locked_until = datetime.utcnow() + timedelta(minutes=30)
```

#### **Files to Create/Modify:**
- `app/models/user.py` - Add lockout fields
- `app/controllers/auth_controller.py` - Add lockout logic

---

### 6. **Password Reset Functionality** ⏳
**Status:** Not Implemented  
**Priority:** 🟡 **MEDIUM**

#### **Why Needed:**
- Users can reset forgotten passwords
- Secure password reset flow
- Email-based reset tokens

#### **Implementation:**
```python
# Generate reset token
reset_token = secrets.token_urlsafe(32)
reset_token_expiry = datetime.utcnow() + timedelta(hours=1)

# Store in database
user.reset_token = reset_token
user.reset_token_expiry = reset_token_expiry

# Send email with reset link
reset_link = f"https://yourapp.com/reset-password?token={reset_token}"

# Verify token and reset password
if user.reset_token == token and user.reset_token_expiry > datetime.utcnow():
    user.password_hash = hash_password(new_password)
    user.reset_token = None
    user.reset_token_expiry = None
```

#### **Files to Create/Modify:**
- `app/models/user.py` - Add reset token fields
- `app/controllers/auth_controller.py` - Add reset endpoints
- `app/services/email_service.py` - Add reset email template
- `templates/reset_password.html` - Reset password page
- `static/js/auth.js` - Reset password JavaScript

---

### 7. **Session Management** ⏳
**Status:** Partial (JWT only)  
**Priority:** 🟢 **LOW**

#### **Why Needed:**
- Revoke sessions (currently JWT can't be revoked)
- Track active sessions
- Logout from all devices

#### **Implementation:**
```python
# Create sessions table
class Session(Base):
    __tablename__ = "sessions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    token = Column(String, unique=True)
    ip_address = Column(String)
    user_agent = Column(String)
    created_at = Column(DateTime)
    expires_at = Column(DateTime)
    is_active = Column(Boolean, default=True)

# On login, create session
session = Session(
    user_id=user.id,
    token=token,
    ip_address=ip_address,
    user_agent=user_agent,
    expires_at=datetime.utcnow() + timedelta(hours=24)
)

# On logout, deactivate session
session.is_active = False

# Check session validity
if not session.is_active or session.expires_at < datetime.utcnow():
    raise HTTPException(401, "Session expired")
```

#### **Files to Create/Modify:**
- `app/models/session.py` - Session model
- `app/services/session_service.py` - Session management
- `app/controllers/auth_controller.py` - Use sessions

---

### 8. **Security Headers** ⏳
**Status:** Not Implemented  
**Priority:** 🟡 **MEDIUM**

#### **Why Needed:**
- XSS protection
- Clickjacking protection
- MIME type sniffing prevention
- HSTS (HTTP Strict Transport Security)

#### **Implementation:**
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    return response
```

#### **Files to Modify:**
- `app/main.py` - Add security headers middleware

---

### 9. **IP Whitelisting/Blacklisting** ⏳
**Status:** Not Implemented  
**Priority:** 🟢 **LOW**

#### **Why Needed:**
- Block known malicious IPs
- Allow only specific IPs for admin access
- Geographic restrictions

#### **Implementation:**
```python
# Create IP list table
class IPList(Base):
    __tablename__ = "ip_lists"
    id = Column(Integer, primary_key=True)
    ip_address = Column(String, unique=True)
    list_type = Column(String)  # 'whitelist' or 'blacklist'
    reason = Column(String)
    created_at = Column(DateTime)

# Check IP in middleware
blacklisted = db.query(IPList).filter(
    IPList.ip_address == ip_address,
    IPList.list_type == 'blacklist'
).first()

if blacklisted:
    raise HTTPException(403, "Access denied")
```

#### **Files to Create/Modify:**
- `app/models/ip_list.py` - IP list model
- `app/middleware/ip_filter.py` - IP filtering middleware
- `app/main.py` - Add middleware

---

### 10. **Password Expiration** ⏳
**Status:** Not Implemented  
**Priority:** 🟢 **LOW**

#### **Why Needed:**
- Force password changes periodically
- Compliance requirements
- Security best practice

#### **Implementation:**
```python
# Add to User model
password_changed_at = Column(DateTime)
password_expires_in_days = Column(Integer, default=90)

# Check on login
if user.password_changed_at:
    days_since_change = (datetime.utcnow() - user.password_changed_at).days
    if days_since_change > user.password_expires_in_days:
        # Force password change
        return redirect("/change-password?expired=true")
```

#### **Files to Modify:**
- `app/models/user.py` - Add password expiration fields
- `app/controllers/auth_controller.py` - Check expiration

---

## 📊 Implementation Priority Summary

| Feature | Priority | Complexity | Estimated Time |
|---------|----------|-----------|---------------|
| Rate Limiting | 🔴 HIGH | Medium | 2-3 days |
| Request Size Limits | 🟡 MEDIUM | Low | 1 day |
| 2FA (TOTP) | 🟡 MEDIUM | High | 5-7 days |
| Account Lockout | 🟡 MEDIUM | Low | 1-2 days |
| Password Reset | 🟡 MEDIUM | Medium | 2-3 days |
| Security Headers | 🟡 MEDIUM | Low | 1 day |
| CORS Configuration | 🟢 LOW | Low | 1 hour |
| Session Management | 🟢 LOW | Medium | 3-4 days |
| IP Whitelisting | 🟢 LOW | Medium | 2 days |
| Password Expiration | 🟢 LOW | Low | 1 day |

---

## 🚀 Quick Start: Rate Limiting (Priority 1)

### Step 1: Install Dependencies
```bash
pip install slowapi
```

### Step 2: Create Rate Limiter
```python
# app/middleware/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
```

### Step 3: Add to Main App
```python
# app/main.py
from app.middleware.rate_limit import limiter
from slowapi.errors import RateLimitExceeded

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, lambda r, exc: JSONResponse(
    status_code=429,
    content={"detail": "Rate limit exceeded"}
))
```

### Step 4: Apply to Endpoints
```python
# app/controllers/auth_controller.py
from app.middleware.rate_limit import limiter

@router.post("/login")
@limiter.limit("5/minute")
def login(...):
    ...
```

---

## 📝 Notes

1. **Rate Limiting** should be implemented first (highest priority)
2. **2FA** is complex but provides significant security boost
3. **CORS** only needed if API accessed from different domains
4. **Security Headers** are easy to implement and provide good protection
5. All features should be tested thoroughly before production

---

## 🔗 Related Documentation

- `docs/SECURITY_FEATURES.md` - Current security features
- `docs/BOILERPLATE_REMOVAL_GUIDE.md` - Project structure
- `README.md` - Project overview

---

**Last Updated:** 2025-12-22  
**Status:** ⏳ Pending Implementation

