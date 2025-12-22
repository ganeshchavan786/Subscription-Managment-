# Phase 1: Rate Limiting - Installation Guide

**Status:** ✅ Ready to Install

---

## 📦 Step 1: Install Dependencies

```bash
pip install slowapi==0.1.9
```

Or update requirements.txt:
```bash
pip install -r requirements.txt
```

---

## ✅ Step 2: Verify Installation

Check if files are in place:
- ✅ `app/middleware/rate_limit.py` exists
- ✅ `app/main.py` has rate limiter configured
- ✅ `app/controllers/auth_controller.py` has rate limits applied

---

## 🧪 Step 3: Test Installation

### **Test 1: Check Rate Limiter is Loaded**
```python
# In Python shell or test
from app.middleware.rate_limit import limiter
print(limiter)  # Should show Limiter object
```

### **Test 2: Test Login Rate Limit**
1. Try to login with wrong password 5 times
2. 6th attempt should return 429 error
3. Check error message is clear

### **Test 3: Test Registration Rate Limit**
1. Try to register 3 times
2. 4th attempt should return 429 error

---

## 🚀 Step 4: Start Application

```bash
# Local development
uvicorn app.main:app --reload

# Or use script
.\tools\start_local_dev.bat
```

---

## ✅ Verification Checklist

- [ ] Dependencies installed
- [ ] Application starts without errors
- [ ] Rate limiter loads successfully
- [ ] Login rate limit works (test manually)
- [ ] Registration rate limit works (test manually)
- [ ] Error messages are clear
- [ ] Logs show rate limit violations

---

## 🐛 Troubleshooting

### **Issue: ModuleNotFoundError: No module named 'slowapi'**
**Solution:** `pip install slowapi==0.1.9`

### **Issue: Rate limiting not working**
**Solution:** 
1. Check `app/main.py` has rate limiter added
2. Check endpoints have `@limiter.limit()` decorator
3. Check logs for errors

### **Issue: Redis connection error**
**Solution:** 
- Rate limiter automatically falls back to memory
- Check Redis is running: `podman ps | grep redis`
- Or ignore (memory storage works fine)

---

## 📝 Next Steps

After installation:
1. ✅ Run manual tests (see `testing.md`)
2. ⏳ Write unit tests
3. ⏳ Write integration tests
4. ⏳ Performance testing
5. ⏳ Deploy to production

---

**Status:** Ready for testing

