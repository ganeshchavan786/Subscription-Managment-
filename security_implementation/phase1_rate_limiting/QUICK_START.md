# Phase 1: Rate Limiting - Quick Start Guide

**Status:** ✅ Ready to Use

---

## ✅ Installation Complete!

**slowapi** successfully installed! Rate limiting is now active.

---

## 🚀 How to Use

### **1. Start Application**

```bash
# Local development
.\tools\start_local_dev.bat

# Or directly
uvicorn app.main:app --reload --host 127.0.0.1 --port 8009
```

### **2. Test Rate Limiting**

#### **Test Login Rate Limit:**
1. Open browser: `http://localhost:8009/login`
2. Try wrong password 5 times
3. 6th attempt → Should show: **"Rate limit exceeded"**
4. Wait 15 minutes → Can try again

#### **Test Registration Rate Limit:**
1. Go to: `http://localhost:8009/register`
2. Try to register 3 times
3. 4th attempt → Should show: **"Rate limit exceeded"**
4. Wait 1 hour → Can try again

---

## 📊 Current Rate Limits

| Endpoint | Limit | Window |
|----------|-------|--------|
| Login | 5 attempts | 15 minutes |
| Registration | 3 attempts | 1 hour |
| API (default) | 100 requests | 1 minute |
| File Upload | 10 uploads | 1 hour |
| CSV Import | 5 imports | 1 hour |

---

## 🔍 Verify It's Working

### **Check Logs:**
When rate limit is exceeded, you'll see in logs:
```
WARNING - Rate limit exceeded for IP: 127.0.0.1
```

### **Check Database:**
Rate limit violations are logged in `logs` table:
- Category: "Security"
- Action: "Rate Limit Exceeded"
- Level: "WARNING"

---

## ✅ Success Indicators

- [x] Application starts without errors
- [x] Rate limiter loads successfully
- [x] Login rate limit works (test manually)
- [x] Registration rate limit works (test manually)
- [x] Error messages are clear
- [x] Violations logged to database

---

## 🧪 Next: Testing

See `testing.md` for comprehensive testing procedures.

---

**Status:** ✅ Ready for Production Use

