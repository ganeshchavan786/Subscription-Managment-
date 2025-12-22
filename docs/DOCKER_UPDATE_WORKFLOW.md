# 🐳 Docker/Podman Update Workflow

## 📋 Overview

जेव्हा तुम्ही नवीन features add करता, changes करता किंवा नवीन release तयार करता, तेव्हा containers update करणे आवश्यक आहे.

---

## 🔄 Complete Update Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    CODE CHANGES MADE                          │
│  - New features added                                        │
│  - Bug fixes                                                 │
│  - Configuration changes                                     │
│  - Dependencies updated (requirements.txt)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 1: Stop Running Containers                 │
│                                                              │
│  podman compose down                                         │
│  (किंवा)                                                     │
│  docker compose down                                         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│         STEP 2: Rebuild Images (with new code)               │
│                                                              │
│  podman compose build --no-cache                            │
│  (किंवा)                                                     │
│  docker compose build --no-cache                            │
│                                                              │
│  Note: --no-cache ensures fresh build                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 3: Start Updated Containers               │
│                                                              │
│  podman compose up -d                                        │
│  (किंवा)                                                     │
│  docker compose up -d                                        │
│                                                              │
│  Note: -d runs in background (detached mode)                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 4: Verify Containers Running              │
│                                                              │
│  podman compose ps                                           │
│  (किंवा)                                                     │
│  docker compose ps                                           │
│                                                              │
│  Check: All containers should be "Up"                        │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 5: Check Application Logs                 │
│                                                              │
│  podman compose logs -f web                                 │
│  (किंवा)                                                     │
│  docker compose logs -f web                                  │
│                                                              │
│  Verify: No errors, application started successfully         │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              STEP 6: Test Application                       │
│                                                              │
│  Open browser: http://localhost:8008                        │
│  Check API: http://localhost:8008/docs                     │
│                                                              │
│  Verify: New features working correctly                     │
└─────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quick Update Commands

### Method 1: One-Line Update (Recommended)

**Podman:**
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down && podman compose build --no-cache && podman compose up -d
```

**Docker:**
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
docker compose down && docker compose build --no-cache && docker compose up -d
```

### Method 2: Step-by-Step Update

**Podman:**
```bash
# Step 1: Stop containers
podman compose down

# Step 2: Rebuild images
podman compose build --no-cache

# Step 3: Start containers
podman compose up -d

# Step 4: Check status
podman compose ps

# Step 5: View logs
podman compose logs -f web
```

**Docker:**
```bash
# Step 1: Stop containers
docker compose down

# Step 2: Rebuild images
docker compose build --no-cache

# Step 3: Start containers
docker compose up -d

# Step 4: Check status
docker compose ps

# Step 5: View logs
docker compose logs -f web
```

---

## 📝 Detailed Update Scenarios

### Scenario 1: Code Changes Only (No Dependencies)

**When:** तुम्ही Python code मध्ये changes केले (controllers, models, services, etc.)

**Commands:**
```bash
# Quick update
podman compose down && podman compose build --no-cache && podman compose up -d

# Verify
podman compose ps
podman compose logs -f web
```

**Time:** ~2-5 minutes

---

### Scenario 2: Dependencies Updated (requirements.txt)

**When:** तुम्ही `requirements.txt` मध्ये नवीन packages add केले

**Commands:**
```bash
# Step 1: Stop containers
podman compose down

# Step 2: Rebuild with new dependencies (this will take longer)
podman compose build --no-cache

# Step 3: Start containers
podman compose up -d

# Step 4: Verify installation
podman compose exec web pip list
```

**Time:** ~5-15 minutes (depending on packages)

---

### Scenario 3: Configuration Changes (.env, docker-compose.yml)

**When:** तुम्ही environment variables किंवा docker-compose.yml मध्ये changes केले

**Commands:**
```bash
# Step 1: Stop containers
podman compose down

# Step 2: Rebuild (if needed)
podman compose build --no-cache

# Step 3: Start with new configuration
podman compose up -d

# Step 4: Verify environment
podman compose exec web env | grep DATABASE
```

**Time:** ~1-2 minutes

---

### Scenario 4: Database Schema Changes

**When:** तुम्ही models मध्ये changes केले (new tables, columns, etc.)

**Commands:**
```bash
# Step 1: Stop containers
podman compose down

# Step 2: Rebuild
podman compose build --no-cache

# Step 3: Start containers
podman compose up -d

# Step 4: Run migrations (if you have migration scripts)
podman compose exec web python -c "from app.database import init_db; init_db()"

# Step 5: Verify database
podman compose exec web python -c "from app.database import engine; print(engine.table_names())"
```

**Time:** ~3-5 minutes

---

### Scenario 5: New Release / Production Deploy

**When:** तुम्ही production साठी नवीन release तयार करता

**Commands:**
```bash
# Step 1: Stop all containers
podman compose down

# Step 2: Remove old images (optional, saves space)
podman image prune -f

# Step 3: Rebuild with fresh cache
podman compose build --no-cache

# Step 4: Tag new version (optional)
podman tag subscriptionsaas-web:latest subscriptionsaas-web:v1.0.0

# Step 5: Start containers
podman compose up -d

# Step 6: Health check
podman compose ps
curl http://localhost:8008/health

# Step 7: View logs
podman compose logs -f
```

**Time:** ~5-10 minutes

---

## 🛠️ Batch Scripts for Easy Updates

### Windows Batch Script (Podman)

**File: `tools/update_podman.bat`**
```batch
@echo off
REM Change to project root directory
cd /d "%~dp0.."

echo ========================================
echo Updating Podman Containers
echo ========================================
echo.

echo Step 1: Stopping containers...
podman compose down
if %errorlevel% neq 0 (
    echo [WARNING] Some containers may not have stopped
)

echo.
echo Step 2: Rebuilding images...
podman compose build --no-cache
if %errorlevel% neq 0 (
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo Step 3: Starting containers...
podman compose up -d
if %errorlevel% neq 0 (
    echo [ERROR] Failed to start containers!
    pause
    exit /b 1
)

echo.
echo Step 4: Checking status...
podman compose ps

echo.
echo ========================================
echo Update Complete!
echo ========================================
echo.
echo Application: http://localhost:8008
echo API Docs: http://localhost:8008/docs
echo.
echo To view logs: podman compose logs -f
echo.
pause
```

### Windows Batch Script (Docker)

**File: `tools/update_docker.bat`**
```batch
@echo off
REM Change to project root directory
cd /d "%~dp0.."

echo ========================================
echo Updating Docker Containers
echo ========================================
echo.

echo Step 1: Stopping containers...
docker compose down
if %errorlevel% neq 0 (
    echo [WARNING] Some containers may not have stopped
)

echo.
echo Step 2: Rebuilding images...
docker compose build --no-cache
if %errorlevel% neq 0 (
    echo [ERROR] Build failed!
    pause
    exit /b 1
)

echo.
echo Step 3: Starting containers...
docker compose up -d
if %errorlevel% neq 0 (
    echo [ERROR] Failed to start containers!
    pause
    exit /b 1
)

echo.
echo Step 4: Checking status...
docker compose ps

echo.
echo ========================================
echo Update Complete!
echo ========================================
echo.
echo Application: http://localhost:8008
echo API Docs: http://localhost:8008/docs
echo.
echo To view logs: docker compose logs -f
echo.
pause
```

---

## 🔍 Verification Steps

### 1. Check Container Status
```bash
podman compose ps
# OR
docker compose ps
```

**Expected Output:**
```
NAME                       STATUS          PORTS
subscription-saas          Up 2 minutes    0.0.0.0:8008->8008/tcp
subscription-saas-redis    Up 2 minutes    0.0.0.0:6379->6379/tcp
subscription-saas-worker    Up 2 minutes    8008/tcp
```

### 2. Check Application Logs
```bash
podman compose logs -f web
# OR
docker compose logs -f web
```

**Look for:**
- ✅ "Uvicorn running on http://0.0.0.0:8008"
- ✅ "Application startup complete"
- ❌ No error messages

### 3. Test Application
```bash
# Health check
curl http://localhost:8008/

# API docs
curl http://localhost:8008/docs

# Open in browser
start http://localhost:8008
```

### 4. Check Specific Service Logs
```bash
# Web service
podman compose logs web

# Worker service
podman compose logs worker

# Redis service
podman compose logs redis

# All services
podman compose logs
```

---

## ⚠️ Troubleshooting

### Issue 1: Build Fails

**Error:** `ERROR: failed to solve: process "/bin/sh -c pip install..." did not complete successfully`

**Solution:**
```bash
# Check requirements.txt syntax
cat requirements.txt

# Try installing dependencies manually
podman compose exec web pip install -r requirements.txt

# Rebuild
podman compose build --no-cache
```

### Issue 2: Containers Not Starting

**Error:** `Error: container already exists`

**Solution:**
```bash
# Remove old containers
podman compose down
podman container prune -f

# Start fresh
podman compose up -d
```

### Issue 3: Port Already in Use

**Error:** `Error: port 8008 is already allocated`

**Solution:**
```bash
# Find process using port
netstat -ano | findstr :8008

# Kill process (Windows)
taskkill /PID <PID> /F

# Or change port in docker-compose.yml
```

### Issue 4: Database Locked

**Error:** `database is locked`

**Solution:**
```bash
# Stop all containers
podman compose down

# Wait a few seconds
timeout /t 5

# Start again
podman compose up -d
```

---

## 📊 Update Checklist

Before updating:
- [ ] Code changes committed to Git
- [ ] `requirements.txt` updated (if needed)
- [ ] Database backup taken (if production)
- [ ] Environment variables checked

During update:
- [ ] Containers stopped successfully
- [ ] Images rebuilt without errors
- [ ] Containers started successfully
- [ ] All services running (web, redis, worker)

After update:
- [ ] Application accessible at http://localhost:8008
- [ ] API docs working at http://localhost:8008/docs
- [ ] No errors in logs
- [ ] New features tested
- [ ] Database migrations applied (if any)

---

## 🎯 Quick Reference

### Most Common Update Command:
```bash
podman compose down && podman compose build --no-cache && podman compose up -d
```

### Check Status:
```bash
podman compose ps
```

### View Logs:
```bash
podman compose logs -f
```

### Stop Everything:
```bash
podman compose down
```

### Clean Everything (Remove images too):
```bash
podman compose down
podman image prune -a -f
```

---

## 📚 Related Files

- `docker-compose.yml` - Container configuration
- `Dockerfile` - Image build instructions
- `requirements.txt` - Python dependencies
- `.env` - Environment variables (if used)

---

**Last Updated:** 2025-12-22  
**Maintained by:** Development Team

