# 💻 Local Development on Windows

## 📋 Overview

Windows machine वर local development करण्यासाठी दोन options आहेत:

1. **Direct Python (Local)** - Fast development, hot-reload
2. **Podman Containers** - Production-like environment

---

## 🚀 Option 1: Direct Python (Recommended for Development)

### Prerequisites:
- ✅ Python 3.11+ installed
- ✅ Virtual environment (optional but recommended)
- ✅ Redis running (for background jobs)

### Step 1: Setup Python Environment

```powershell
# Navigate to project directory
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# Create virtual environment (if not exists)
python -m venv venv

# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Step 2: Setup Redis

**Option A: Install Redis on Windows**
```powershell
# Download Redis for Windows
# https://github.com/microsoftarchive/redis/releases
# Or use WSL Redis
```

**Option B: Use Docker/Podman for Redis only**
```powershell
# Start only Redis container
podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
```

**Option C: Use Redis Cloud (Free tier)**
- Sign up at https://redis.com/try-free/
- Get connection string
- Update `.env` file

### Step 3: Configure Environment

Create `.env` file in project root:
```env
DATABASE_URL=sqlite:///./subscription_saas.db
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_HOST=localhost
REDIS_PORT=6379
```

### Step 4: Initialize Database

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Initialize database
python -c "from app.database import init_db; init_db()"
```

### Step 5: Start Application

**Method 1: Using Batch Script**
```cmd
.\tools\run.bat
# किंवा
.\tools\run_network.bat
```

**Method 2: Direct PowerShell Command**
```powershell
# Stop any existing Python processes
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force

# Start server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

**Method 3: Using PowerShell Script**
```powershell
.\tools\start_server_network.ps1
```

### Step 6: Start Background Worker (Separate Terminal)

```powershell
# Open new PowerShell window
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\venv\Scripts\Activate.ps1

# Start worker
python -m app.workers.job_worker
```

**किंवा batch script:**
```cmd
.\tools\start_worker.bat
```

### Step 7: Access Application

- **Web Application:** http://localhost:8008
- **API Documentation:** http://localhost:8008/docs
- **Admin Dashboard:** http://localhost:8008/admin

---

## 🐳 Option 2: Podman for Development

### Prerequisites:
- ✅ Podman installed
- ✅ Podman Compose available

### Step 1: Start Containers

```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# Start all services
.\tools\start_podman.bat

# किंवा manually
podman compose up -d
```

### Step 2: View Logs

```powershell
# All services
podman compose logs -f

# Specific service
podman compose logs -f web
podman compose logs -f worker
podman compose logs -f redis
```

### Step 3: Access Application

- **Web Application:** http://localhost:8008
- **API Documentation:** http://localhost:8008/docs

### Step 4: Update After Code Changes

```powershell
# Quick update
.\tools\quick_update_podman.bat

# किंवा manually
podman compose down
podman compose build --no-cache
podman compose up -d
```

---

## 🔄 Development Workflow Comparison

### Direct Python (Fast Development):
```
✅ Advantages:
- Fast startup (no container build)
- Hot-reload works instantly
- Easy debugging
- Direct file access
- Less resource usage

❌ Disadvantages:
- Need to setup Redis separately
- Environment differences from production
- Need to manage dependencies manually
```

### Podman (Production-like):
```
✅ Advantages:
- Same environment as production
- All services in one command
- Isolated environment
- Easy to share with team

❌ Disadvantages:
- Slower startup (container build)
- More resource usage
- Need to rebuild after changes
```

---

## 📝 Quick Start Commands

### Local Development (Direct Python):

**Terminal 1 - Web Server:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

**Terminal 2 - Background Worker:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\venv\Scripts\Activate.ps1
python -m app.workers.job_worker
```

**Terminal 3 - Redis (if using Podman):**
```powershell
podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
```

### Podman Development:

**Single Command:**
```powershell
.\tools\start_podman.bat
```

**Update After Changes:**
```powershell
.\tools\quick_update_podman.bat
```

---

## 🛠️ Useful Development Commands

### Check Server Status:
```powershell
# Check if port 8008 is in use
netstat -ano | findstr :8008

# Check Python processes
Get-Process python

# Check server response
curl http://localhost:8008
```

### Stop Server:
```powershell
# Stop all Python processes
Get-Process python | Stop-Process -Force

# किंवा specific port
$process = Get-NetTCPConnection -LocalPort 8008 -ErrorAction SilentlyContinue | Select-Object -ExpandProperty OwningProcess -Unique
if ($process) { Stop-Process -Id $process -Force }
```

### Restart Server:
```powershell
# Using batch script
.\tools\restart_server.bat

# किंवा manually
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

### View Logs:
```powershell
# Application logs (if using file logging)
Get-Content app.log -Tail 50 -Wait

# Podman logs
podman compose logs -f web
```

---

## 🔧 Development Setup Scripts

### Create Virtual Environment:
```powershell
# Create venv
python -m venv venv

# Activate
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### Setup Redis (Podman):
```powershell
# Start Redis container
podman run -d --name redis-dev -p 6379:6379 redis:7-alpine

# Check Redis
podman exec -it redis-dev redis-cli ping
# Should return: PONG

# Stop Redis
podman stop redis-dev
podman rm redis-dev
```

---

## 📊 Development vs Production

### Development (Local Python):
- ✅ Fast iteration
- ✅ Easy debugging
- ✅ Direct code changes
- ✅ Hot-reload enabled

### Production (Podman):
- ✅ Consistent environment
- ✅ Isolated services
- ✅ Easy deployment
- ✅ Scalable

---

## 🎯 Recommended Setup

### For Active Development:
**Use Direct Python** - Fastest way to develop and test changes

```powershell
# Terminal 1: Web Server
.\venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload

# Terminal 2: Worker
.\venv\Scripts\Activate.ps1
python -m app.workers.job_worker

# Terminal 3: Redis (Podman)
podman run -d --name redis-dev -p 6379:6379 redis:7-alpine
```

### For Testing Production-like Environment:
**Use Podman** - Test in production-like setup

```powershell
.\tools\start_podman.bat
```

---

## 🚨 Troubleshooting

### Issue 1: Port 8008 Already in Use

**Solution:**
```powershell
# Find process
netstat -ano | findstr :8008

# Kill process (replace PID)
taskkill /PID <PID> /F

# किंवा
Get-Process python | Stop-Process -Force
```

### Issue 2: Redis Connection Error

**Solution:**
```powershell
# Check Redis is running
podman ps | findstr redis

# Start Redis if not running
podman run -d --name redis-dev -p 6379:6379 redis:7-alpine

# Test connection
podman exec -it redis-dev redis-cli ping
```

### Issue 3: Module Not Found

**Solution:**
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### Issue 4: Database Locked

**Solution:**
```powershell
# Stop all Python processes
Get-Process python | Stop-Process -Force

# Wait a few seconds
Start-Sleep -Seconds 2

# Restart server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

---

## 📚 Related Files

- `tools/run.bat` - Basic server start
- `tools/run_network.bat` - Network access
- `tools/restart_server.bat` - Restart server
- `tools/start_worker.bat` - Start background worker
- `tools/start_podman.bat` - Start Podman containers
- `requirements.txt` - Python dependencies

---

## ✅ Quick Checklist

### Local Development Setup:
- [ ] Python 3.11+ installed
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] Redis running (Podman or local)
- [ ] Database initialized
- [ ] Server started
- [ ] Worker started (if needed)
- [ ] Application accessible at http://localhost:8008

---

**Last Updated:** 2025-12-22  
**For Production Deployment:** See `docs/DOCKER_UPDATE_WORKFLOW.md`

