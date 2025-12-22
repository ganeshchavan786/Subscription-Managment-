# ⚡ Local Development - Quick Start

## 🚀 Fastest Way to Start Development

### Step 1: Setup (One Time)
```cmd
.\tools\setup_local_dev.bat
```

### Step 2: Start Development Server
```cmd
.\tools\start_local_dev.bat
```

### Step 3: Start Worker (New Terminal)
```cmd
.\tools\start_local_dev_worker.bat
```

### Step 4: Access Application
- **Web:** http://localhost:8008
- **API Docs:** http://localhost:8008/docs

---

## 📋 What Each Script Does

### `setup_local_dev.bat`
- ✅ Creates virtual environment
- ✅ Installs all dependencies
- ✅ Checks Python installation
- ✅ Provides Redis setup instructions

### `start_local_dev.bat`
- ✅ Activates virtual environment
- ✅ Starts Redis (if using Podman)
- ✅ Starts web server with hot-reload
- ✅ Accessible on network (0.0.0.0:8008)

### `start_local_dev_worker.bat`
- ✅ Activates virtual environment
- ✅ Checks Redis connection
- ✅ Starts background job worker

---

## 🔄 Development Workflow

```
1. Make code changes
   ↓
2. Save file
   ↓
3. Server auto-reloads (hot-reload enabled)
   ↓
4. Test changes immediately
```

**No need to restart server!** Hot-reload automatically picks up changes.

---

## 🎯 Quick Commands

### Start Everything:
```powershell
# Terminal 1: Web Server
.\tools\start_local_dev.bat

# Terminal 2: Worker
.\tools\start_local_dev_worker.bat
```

### Manual Start (PowerShell):
```powershell
# Activate venv
.\venv\Scripts\Activate.ps1

# Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

# Start worker (new terminal)
python -m app.workers.job_worker
```

### Stop Server:
```powershell
# Stop all Python processes
Get-Process python | Stop-Process -Force
```

---

## 📚 Full Documentation

Complete guide: `docs/LOCAL_DEVELOPMENT_WINDOWS.md`

---

**Tip:** Use local development for fast iteration, Podman for production-like testing!

