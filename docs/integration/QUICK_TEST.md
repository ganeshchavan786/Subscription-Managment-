# Quick Test Guide - Background Jobs

## 🚀 Quick Start Testing

### Step 1: Start Services (3 Terminals)

**Terminal 1 - Redis:**
```bash
redis-server
```

**Terminal 2 - Worker:**
```bash
start_worker.bat
```

**Terminal 3 - Application:**
```bash
python -m uvicorn app.main:app --reload
```

---

### Step 2: Run Automated Test

```bash
python scripts/test_background_jobs.py
```

**Expected Output:**
```
[PASS] - Redis Connection
[PASS] - Job Queue Service
[PASS] - API Login
[PASS] - Subscription Creation (Email Queue)
[PASS] - Job Status Check

Total: 5/5 tests passed
```

---

### Step 3: Manual Test - Create Subscription

1. Open browser: `http://127.0.0.1:8008`
2. Login: `admin@test.com` / `Admin@123`
3. Go to Subscriptions
4. Click "Add Subscription"
5. Fill form and submit

**What to Check:**
- ✅ Subscription created **instantly** (no wait)
- ✅ Worker terminal shows email job
- ✅ Email sent in background

---

### Step 4: Manual Test - CSV Import

1. Go to Customers page
2. Click "Import CSV"
3. Upload CSV file

**What to Check:**
- ✅ **Instant response** with job_id
- ✅ Worker terminal shows import processing
- ✅ File processed in background

---

## ✅ Success Indicators

### Worker Terminal Should Show:
```
🚀 Job Worker Started!
📡 Connected to Redis
⏳ Polling for jobs every 2 seconds...

============================================================
📦 Job #1 Found: 48095477-f65...
   Function: app.workers.tasks.send_email_task
   Args: [1, 'subscription_created']
============================================================
⚙️  Executing job...
✅ Job completed successfully!
```

### Application Response:
- **Before:** 2-5 seconds wait
- **After:** < 1 second instant response

---

## 🐛 Quick Troubleshooting

**Jobs not processing?**
- Check worker terminal is running
- Check Redis: `redis-cli ping`

**Import not working?**
- Check `uploads/` directory exists
- Check worker terminal for errors

**Email not sending?**
- Check email settings in Admin
- Check worker terminal for email errors

---

**All tests passed? You're ready to use background jobs!** 🎉

