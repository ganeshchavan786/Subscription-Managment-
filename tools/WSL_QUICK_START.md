# WSL Ubuntu - Quick Start

## 🚀 WSL मध्ये Server Start करण्यासाठी

---

## ✅ Step 1: Make Script Executable (First Time Only)

```bash
chmod +x restart_server.sh
```

---

## ✅ Step 2: Run Restart Script

```bash
./restart_server.sh
```

---

## 📋 Alternative: Simple Start (If No Process Running)

```bash
./run.sh
```

---

## 🎯 What You'll See

```
========================================
Restarting Subscription SaaS Server
========================================

Stopping any existing server on port 8008...
Killing process 12345
Process killed

Waiting 2 seconds...

Starting server on 0.0.0.0:8008 (Network Access)...

Server will be accessible from:
  - Local: http://127.0.0.1:8008
  - Network: http://192.168.0.149:8008

========================================
IMPORTANT: Check the output below
========================================

You should see: 'Uvicorn running on http://0.0.0.0:8008'
NOT: 'Uvicorn running on http://127.0.0.1:8008'

INFO:     Uvicorn running on http://0.0.0.0:8008 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

---

## ✅ Success!

Server चालू झाल्यावर:
- ✅ Browser मध्ये: `http://localhost:8008`
- ✅ Hot reload enabled - Changes ताबडतोब दिसतात!

---

## 🛑 Stop Server

```bash
Ctrl + C
```

---

**WSL मध्ये आता restart script ready आहे!** 🎉

