# Troubleshooting Connection Issues

## ❌ Error: ERR_CONNECTION_REFUSED

### Possible Causes:
1. **Server is not running**
2. **Server running on wrong host**
3. **Firewall blocking connection**
4. **Port already in use**

---

## 🔍 Step-by-Step Troubleshooting

### Step 1: Check if Server is Running

```bash
# Check if port 8008 is in use
netstat -ano | findstr :8008

# Check Python processes
tasklist | findstr python
```

**Expected Output:**
- If server is running, you should see: `TCP    0.0.0.0:8008    0.0.0.0:0    LISTENING`

---

### Step 2: Start the Server

**Make sure you're in the project directory:**
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

**Then start server:**
```bash
run.bat
```

**Or manually:**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

---

### Step 3: Verify Server Started

**Look for this output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8008 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

### Step 4: Test Local Access First

**Before testing network access, test locally:**

1. **Same machine:**
   - Open browser
   - Go to: `http://127.0.0.1:8008`
   - Or: `http://localhost:8008`

2. **If local works, then test network:**
   - Go to: `http://192.168.0.149:8008`

---

## 🔧 Common Fixes

### Fix 1: Server Not Running

**Problem:** Server process not started

**Solution:**
```bash
# Navigate to project directory
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# Start server
run.bat
```

---

### Fix 2: Port Already in Use

**Problem:** Another application using port 8008

**Solution:**
```bash
# Find process using port 8008
netstat -ano | findstr :8008

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or use different port
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
```

---

### Fix 3: Firewall Issue

**Problem:** Windows Firewall blocking connection

**Solution:**
```powershell
# Run PowerShell as Administrator
netsh advfirewall firewall add rule name="Subscription SaaS" dir=in action=allow protocol=TCP localport=8008

# Or disable firewall temporarily for testing (NOT recommended for production)
```

---

### Fix 4: Wrong Host Binding

**Problem:** Server running on 127.0.0.1 instead of 0.0.0.0

**Solution:**
```bash
# Make sure you use --host 0.0.0.0
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

---

## ✅ Quick Test Checklist

- [ ] Server is running (check terminal output)
- [ ] Port 8008 is listening (check netstat)
- [ ] Local access works (`http://127.0.0.1:8008`)
- [ ] Firewall rule added
- [ ] Using correct IP (`192.168.0.149`)
- [ ] Same Wi-Fi network (for mobile access)

---

## 🚀 Quick Start Command

```bash
# 1. Navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# 2. Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

# 3. Test locally first
# Open browser: http://127.0.0.1:8008

# 4. Then test network
# Open browser: http://192.168.0.149:8008
```

---

## 📱 Mobile Access Troubleshooting

**If mobile can't connect:**

1. **Check Wi-Fi:**
   - Mobile and computer on same Wi-Fi network?

2. **Check IP:**
   - Run `ipconfig` on computer
   - Use Wi-Fi adapter IP (not Ethernet)

3. **Check Firewall:**
   - Windows Firewall allowing port 8008?

4. **Test from computer first:**
   - If `http://192.168.0.149:8008` works on computer, it should work on mobile

---

## 🆘 Still Not Working?

**Try these:**

1. **Use different port:**
   ```bash
   python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
   # Then access: http://192.168.0.149:8009
   ```

2. **Check antivirus:**
   - Some antivirus block ports
   - Temporarily disable for testing

3. **Check router settings:**
   - Some routers block local network access
   - Check router firewall settings

---

**Need more help? Check the server terminal output for error messages!**

