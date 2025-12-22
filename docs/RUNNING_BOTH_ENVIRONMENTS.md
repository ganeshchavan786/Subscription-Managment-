# 🔄 Running Both Podman and Local Development Simultaneously

## 📋 Overview

तुम्ही Podman containers (port 8008) आणि Direct Python development (port 8009) एकाच वेळी run करू शकता!

**Benefits:**
- ✅ Podman: Production-like testing
- ✅ Local Python: Fast development with hot-reload
- ✅ Compare both environments side-by-side
- ✅ Test changes in local dev, verify in Podman

---

## 🚀 Quick Start

### Podman Containers (Port 8008):
```cmd
.\tools\start_podman.bat
```
**Access:** http://localhost:8008

### Local Development (Port 8009):
```cmd
.\tools\start_local_dev_port_8009.bat
```
**Access:** http://localhost:8009

---

## 📊 Port Configuration

```
┌─────────────────────────────────────────────────┐
│  Podman Containers (Production-like)            │
│  Port: 8008                                      │
│  URL: http://localhost:8008                      │
│  Status: Running in containers                  │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  Local Python Development (Fast Dev)            │
│  Port: 8009                                      │
│  URL: http://localhost:8009                      │
│  Status: Running directly on Windows            │
└─────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────┐
│  Shared Services                                 │
│  Redis: localhost:6379 (Podman container)       │
│  Database: subscription_saas.db (shared file)   │
└─────────────────────────────────────────────────┘
```

---

## 🔧 Setup Instructions

### Step 1: Start Podman Containers

```cmd
.\tools\start_podman.bat
```

**Verify:**
```cmd
podman compose ps
```

**Expected Output:**
```
NAME                       STATUS          PORTS
subscription-saas          Up              0.0.0.0:8008->8008/tcp
subscription-saas-redis    Up              0.0.0.0:6379->6379/tcp
subscription-saas-worker   Up              8008/tcp
```

**Access:** http://localhost:8008

---

### Step 2: Start Local Development Server

**New Terminal Window:**
```cmd
.\tools\start_local_dev_port_8009.bat
```

**किंवा Manual PowerShell:**
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Start on port 8009
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
```

**Access:** http://localhost:8009

---

### Step 3: Start Local Worker (Optional)

**Another Terminal Window:**
```cmd
.\tools\start_local_dev_worker.bat
```

**Note:** Worker will use the same Redis (port 6379) from Podman container.

---

## 📝 Complete Workflow

### Terminal 1: Podman Containers
```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\tools\start_podman.bat
```

**Status:** Running on port 8008

---

### Terminal 2: Local Development Server
```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\tools\start_local_dev_port_8009.bat
```

**Status:** Running on port 8009 with hot-reload

---

### Terminal 3: Local Worker (Optional)
```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\tools\start_local_dev_worker.bat
```

**Status:** Processing background jobs

---

## 🎯 Use Cases

### Development Workflow:
```
1. Make code changes
   ↓
2. Test in Local Dev (port 8009) - Fast iteration
   ↓
3. Verify in Podman (port 8008) - Production-like
   ↓
4. Compare results
```

### Testing:
- **Local Dev (8009):** Quick testing, hot-reload
- **Podman (8008):** Production environment testing

---

## 🔍 Verification

### Check Both Servers Running:

**Podman (Port 8008):**
```powershell
curl http://localhost:8008
# किंवा
start http://localhost:8008
```

**Local Dev (Port 8009):**
```powershell
curl http://localhost:8009
# किंवा
start http://localhost:8009
```

### Check Ports:
```powershell
netstat -ano | findstr ":8008"
netstat -ano | findstr ":8009"
```

**Expected:**
- Port 8008: Podman container
- Port 8009: Local Python process

---

## ⚙️ Configuration

### Shared Resources:

**Redis:** Both use same Redis (Podman container on port 6379)
```powershell
# Redis is shared, so background jobs work for both
podman ps | findstr redis
```

**Database:** Both use same SQLite file
```
subscription_saas.db (shared file)
```

**Note:** Be careful with database writes from both environments simultaneously!

---

## 🚨 Important Notes

### 1. Database Sharing:
- ✅ Both environments share the same database file
- ⚠️ Avoid simultaneous writes from both
- 💡 Use one environment for writes, other for reads

### 2. Redis Connection:
- ✅ Both use Podman Redis (port 6379)
- ✅ Background jobs work for both
- ✅ Job queue is shared

### 3. Port Conflicts:
- ✅ Port 8008: Podman (reserved)
- ✅ Port 8009: Local Dev (reserved)
- ✅ Port 6379: Redis (Podman)

### 4. Hot Reload:
- ✅ Local Dev (8009): Hot-reload enabled
- ❌ Podman (8008): Requires rebuild for changes

---

## 🔄 Update Workflow

### When Code Changes:

**Local Dev (Port 8009):**
- ✅ Auto-reloads (hot-reload)
- ✅ Changes visible immediately
- ✅ No restart needed

**Podman (Port 8008):**
- ❌ Requires rebuild
- ❌ Run: `.\tools\quick_update_podman.bat`
- ✅ Test production-like environment

---

## 📊 Comparison Table

| Feature | Podman (8008) | Local Dev (8009) |
|---------|---------------|------------------|
| **Port** | 8008 | 8009 |
| **Hot Reload** | ❌ No | ✅ Yes |
| **Startup Time** | ~30-60s | ~2-5s |
| **Environment** | Production-like | Development |
| **Update Method** | Rebuild containers | Auto-reload |
| **Resource Usage** | Higher | Lower |
| **Best For** | Production testing | Fast development |

---

## 🛠️ Troubleshooting

### Issue 1: Port 8009 Already in Use

**Solution:**
```powershell
# Find process
netstat -ano | findstr :8009

# Kill process
taskkill /PID <PID> /F
```

### Issue 2: Redis Connection Error (Local Dev)

**Solution:**
```powershell
# Check Podman Redis is running
podman ps | findstr redis

# Start if not running
podman compose up -d redis
```

### Issue 3: Database Locked

**Solution:**
- Stop one environment
- Or use separate database files (not recommended)

---

## 📚 Quick Reference

### Start Both:
```cmd
# Terminal 1: Podman
.\tools\start_podman.bat

# Terminal 2: Local Dev
.\tools\start_local_dev_port_8009.bat
```

### Access:
- **Podman:** http://localhost:8008
- **Local Dev:** http://localhost:8009

### Stop:
```cmd
# Stop Podman
.\tools\stop_podman.bat

# Stop Local Dev
Ctrl+C in terminal
```

---

## ✅ Recommended Setup

### For Active Development:
1. **Start Podman** (port 8008) - Keep running
2. **Start Local Dev** (port 8009) - Fast iteration
3. **Make changes** - Test in local dev first
4. **Verify in Podman** - After changes work

### Benefits:
- ✅ Fast development cycle
- ✅ Production-like testing
- ✅ Compare both environments
- ✅ Shared Redis for background jobs

---

**Last Updated:** 2025-12-22  
**Related:** `docs/LOCAL_DEVELOPMENT_WINDOWS.md`

