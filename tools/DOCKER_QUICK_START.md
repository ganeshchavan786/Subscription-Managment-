# 🐳 Docker Quick Start Guide

## ✅ Docker Install Check

### Step 1: Check Docker Installation

**PowerShell मध्ये:**
```powershell
docker --version
docker compose version
```

**जर command not found असेल तर:**
1. Docker Desktop restart करा
2. किंवा Docker Desktop install करा: https://www.docker.com/products/docker-desktop

---

## 🚀 Docker मध्ये Application Start करण्यासाठी

### Step 1: Docker Desktop Start करा

1. **Docker Desktop** open करा
2. Wait करा जोपर्यंत Docker running होत नाही (system tray मध्ये icon दिसेल)

### Step 2: Project Directory मध्ये जा

```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### Step 3: Docker Compose वापरून Start करा

**Docker Compose V2 (New - Recommended):**
```powershell
docker compose up -d
```

**Docker Compose V1 (Old):**
```powershell
docker-compose up -d
```

**Note:** जर `docker-compose` command not found असेल, तर `docker compose` (without hyphen) वापरा.

---

## 📊 Check Status

### Containers Status:
```powershell
docker compose ps
# OR
docker-compose ps
```

### All Running Containers:
```powershell
docker ps
```

---

## 📋 View Logs

### All Services:
```powershell
docker compose logs -f
```

### Specific Service:
```powershell
# Web service
docker compose logs -f web

# Worker service
docker compose logs -f worker

# Redis service
docker compose logs -f redis
```

---

## 🌐 Access Application

- **Web Application:** http://localhost:8008
- **API Docs:** http://localhost:8008/docs
- **Admin Dashboard:** http://localhost:8008/admin

---

## 🛑 Stop Services

```powershell
docker compose down
# OR
docker-compose down
```

---

## 🔄 Restart Services

```powershell
docker compose restart
# OR
docker-compose restart
```

---

## 🔨 Rebuild After Code Changes

```powershell
docker compose up -d --build
# OR
docker-compose up -d --build
```

---

## 🧹 Cleanup

### Stop and Remove Containers:
```powershell
docker compose down
```

### Remove Everything (Containers, Networks, Volumes):
```powershell
docker compose down -v
```

---

## 🔍 Troubleshooting

### Issue 1: Docker Command Not Found

**Solution:**
1. Docker Desktop install करा: https://www.docker.com/products/docker-desktop
2. Docker Desktop restart करा
3. PowerShell restart करा

### Issue 2: Port 8008 Already in Use

**Solution:**
1. Existing server stop करा:
   ```powershell
   # Find process using port 8008
   netstat -ano | findstr :8008
   # Kill process (replace PID)
   taskkill /PID <PID> /F
   ```

2. किंवा `docker-compose.yml` मध्ये port change करा:
   ```yaml
   ports:
     - "8009:8008"  # Use different host port
   ```

### Issue 3: Build Errors

**Solution:**
```powershell
# Clean build
docker compose build --no-cache
docker compose up -d
```

### Issue 4: Database Not Persisting

**Solution:**
- Check `./subscription_saas.db` file exists
- Check volume mount in `docker-compose.yml`

---

## 📦 Services

### 1. Web Service (FastAPI)
- **Port:** 8008
- **Container:** subscription-saas
- **Purpose:** Main application server

### 2. Redis Service
- **Port:** 6379
- **Container:** subscription-saas-redis
- **Purpose:** Job queue for background tasks

### 3. Worker Service
- **Container:** subscription-saas-worker
- **Purpose:** Process background jobs (emails, reports, CSV imports)

---

## ✅ Quick Commands Summary

```powershell
# Start
docker compose up -d

# Stop
docker compose down

# Logs
docker compose logs -f

# Rebuild
docker compose up -d --build

# Status
docker compose ps

# Restart
docker compose restart
```

---

## 🎯 Expected Output

### After `docker compose up -d`:

```
[+] Building 60.2s
 => [web 1/8] FROM docker.io/library/python:3.11-bookworm
 => [web 2/8] WORKDIR /app
 => [web 3/8] RUN apt-get update && apt-get install -y...
 => [web 4/8] RUN pip install --upgrade pip setuptools wheel
 => [web 5/8] COPY requirements.txt .
 => [web 6/8] RUN pip install --no-cache-dir --upgrade -r requirements.txt
[+] Running 3/3
 ✔ Container subscription-saas-redis-1  Started
 ✔ Container subscription-saas-web-1    Started
 ✔ Container subscription-saas-worker-1  Started
```

### After `docker compose ps`:

```
NAME                        STATUS         PORTS
subscription-saas           Up             0.0.0.0:8008->8008/tcp
subscription-saas-redis     Up             0.0.0.0:6379->6379/tcp
subscription-saas-worker    Up
```

---

## 📝 Notes

1. **Database Persistence:** Database file (`subscription_saas.db`) is mounted as volume, so data persists across container restarts.

2. **Uploads:** Upload directory (`uploads/`) is mounted, so uploaded files persist.

3. **Redis Data:** Redis data is stored in a named volume `redis-data`.

4. **First Build:** First time build करताना 2-5 minutes लागू शकतात (dependencies download करण्यासाठी).

---

**Docker setup complete!** 🐳

**Access:** http://localhost:8008

