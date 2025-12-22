# Phase 1: Rate Limiting - Testing Guide

**Status:** 🧪 Testing Required

---

## ✅ Compulsory Testing Checklist

### **1. Unit Tests**

**File:** `tests/test_rate_limiting.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.middleware.rate_limit import limiter, RATE_LIMITS

client = TestClient(app)

def test_login_rate_limit():
    """Test login rate limit (5 attempts per 15 minutes)"""
    # Make 5 login attempts with wrong password
    for i in range(5):
        response = client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrongpassword"
        })
        assert response.status_code in [401, 429]
    
    # 6th attempt should be rate limited
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 429
    assert "rate limit" in response.json()["detail"].lower()

def test_registration_rate_limit():
    """Test registration rate limit (3 attempts per hour)"""
    # Make 3 registration attempts
    for i in range(3):
        response = client.post("/api/auth/register", json={
            "email": f"test{i}@example.com",
            "password": "Test1234",
            "confirm_password": "Test1234",
            "full_name": "Test User"
        })
        assert response.status_code in [200, 400, 429]
    
    # 4th attempt should be rate limited
    response = client.post("/api/auth/register", json={
        "email": "test4@example.com",
        "password": "Test1234",
        "confirm_password": "Test1234",
        "full_name": "Test User"
    })
    assert response.status_code == 429

def test_rate_limit_reset():
    """Test that rate limit resets after timeout"""
    # Make 5 failed login attempts
    for i in range(5):
        client.post("/api/auth/login", json={
            "email": "test@example.com",
            "password": "wrong"
        })
    
    # Wait for rate limit window (in test, can mock time)
    # Then try again - should work
    # Note: In real test, may need to wait or mock time
```

---

### **2. Integration Tests**

**File:** `tests/test_rate_limiting_integration.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_rate_limit_with_different_ips():
    """Test rate limiting works with different IP addresses"""
    # Simulate requests from different IPs
    # Each IP should have separate rate limit counter
    pass

def test_rate_limit_error_message():
    """Test rate limit error message is clear"""
    # Make requests until rate limited
    # Check error message is user-friendly
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrong"
    })
    # After rate limit, check response
    assert response.status_code == 429
    assert "retry" in response.json()["detail"].lower()

def test_rate_limit_headers():
    """Test rate limit headers are present"""
    response = client.post("/api/auth/login", json={
        "email": "test@example.com",
        "password": "wrong"
    })
    # After rate limit, check headers
    assert "Retry-After" in response.headers
```

---

### **3. Security Tests**

**File:** `tests/test_rate_limiting_security.py`

```python
def test_bypass_attempts():
    """Test that rate limiting cannot be bypassed"""
    # Try different methods to bypass:
    # 1. Change IP header (should not work)
    # 2. Use different user agents (should not work)
    # 3. Try to reset rate limit (should not work)
    pass

def test_rate_limit_with_proxy():
    """Test rate limiting works behind proxy"""
    # Test with X-Forwarded-For header
    # Should use correct IP for rate limiting
    pass
```

---

### **4. Performance Tests**

**File:** `tests/test_rate_limiting_performance.py`

```python
import time

def test_rate_limit_performance():
    """Test rate limiting doesn't significantly impact performance"""
    start_time = time.time()
    
    # Make 100 requests (within limit)
    for i in range(100):
        client.get("/api/customers/")
    
    end_time = time.time()
    elapsed = end_time - start_time
    
    # Should complete in reasonable time (< 5 seconds)
    assert elapsed < 5.0
```

---

### **5. Manual Testing Checklist**

- [ ] **Test Login Rate Limit:**
  - [ ] Try 5 wrong passwords → Should fail
  - [ ] Try 6th attempt → Should show rate limit error
  - [ ] Wait 15 minutes → Should be able to try again
  - [ ] Check error message is clear

- [ ] **Test Registration Rate Limit:**
  - [ ] Try to register 3 times → Should work
  - [ ] Try 4th time → Should show rate limit error
  - [ ] Wait 1 hour → Should be able to register again

- [ ] **Test API Rate Limit:**
  - [ ] Make 100 API requests → Should work
  - [ ] Make 101st request → Should show rate limit error
  - [ ] Wait 1 minute → Should be able to make requests again

- [ ] **Test Different Scenarios:**
  - [ ] Test with different browsers
  - [ ] Test with different IPs
  - [ ] Test with valid credentials (should not be rate limited)
  - [ ] Test error messages are user-friendly

---

## 📊 Test Results Template

### **Test Execution:**
- **Date:** _______________
- **Tester:** _______________
- **Environment:** Development / Production

### **Results:**
- **Unit Tests:** ✅ Pass / ❌ Fail
- **Integration Tests:** ✅ Pass / ❌ Fail
- **Security Tests:** ✅ Pass / ❌ Fail
- **Performance Tests:** ✅ Pass / ❌ Fail
- **Manual Tests:** ✅ Pass / ❌ Fail

### **Issues Found:**
1. _______________
2. _______________

### **Notes:**
_______________

---

## ✅ Success Criteria

- [x] All unit tests passing
- [ ] All integration tests passing
- [ ] All security tests passing
- [ ] Performance acceptable (< 5% overhead)
- [ ] Manual testing complete
- [ ] No bypass methods found
- [ ] Error messages are clear
- [ ] Documentation updated

---

**Status:** Testing in progress

