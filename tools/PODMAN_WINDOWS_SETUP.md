# 🐳 Podman Windows Setup Guide

## ✅ Podman Installed!

Podman is a Docker-compatible container engine that doesn't require a daemon. It works similarly to Docker but with some differences.

---

## 📋 Prerequisites

1. **Podman Desktop** installed
   - Download: https://podman-desktop.io/
   - OR **Podman** installed via package manager

2. **Podman Compose** (for docker-compose.yml support)
   - Usually included with Podman Desktop
   - OR install separately: `pip install podman-compose`

---

## ✅ Step 1: Podman Check करा

### Method 1: Batch Script (Easy)

**Double-click करा:**
```
check_podman.bat
```

### Method 2: Manual Check

**CMD मध्ये:**
```cmd
podman --version
podman compose version
podman ps
```

**Expected Output:**
```
podman version 4.9.0
Podman Compose version 1.0.3
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

---

## 🚀 Step 2: Application Start करा

### Method 1: Batch Script (Easy - Recommended)

**Double-click करा:**
```
start_podman.bat
```

हे script automatically:
- Podman check करेल
- Podman Compose detect करेल
- Containers build करेल
- Application start करेल

### Method 2: Manual Commands

**CMD मध्ये project directory मध्ये:**

```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

REM Try Podman Compose first
podman compose up -d --build

REM If not available, use podman-compose
podman-compose up -d --build
```

---

## 📊 Step 3: Check Status

### Method 1: Batch Script

**Double-click करा:**
```
check_podman.bat
```

### Method 2: Manual Command

```cmd
podman compose ps
# OR
podman-compose ps
```

**Expected Output:**
```
NAME                        STATUS         PORTS
subscription-saas           Up             0.0.0.0:8008->8008/tcp
subscription-saas-redis     Up             0.0.0.0:6379->6379/tcp
subscription-saas-worker     Up
```

---

## 📋 View Logs

### Method 1: Batch Script

**Double-click करा:**
```
podman_logs.bat
```

**किंवा specific service साठी:**
```
podman_logs.bat web
podman_logs.bat worker
podman_logs.bat redis
```

### Method 2: Manual Command

```cmd
REM All services
podman compose logs -f

REM Specific service
podman compose logs -f web
podman compose logs -f worker
podman compose logs -f redis
```

---

## 🛑 Stop Application

### Method 1: Batch Script

**Double-click करा:**
```
stop_podman.bat
```

### Method 2: Manual Command

```cmd
podman compose down
# OR
podman-compose down
```

---

## 🌐 Access Application

After starting containers:

- **Web Application:** http://localhost:8008
- **API Documentation:** http://localhost:8008/docs
- **Admin Dashboard:** http://localhost:8008/admin

---

## 🔧 Available Batch Scripts

### 1. `check_podman.bat`
- Podman installation check करते
- Podman Compose check करते
- Current containers दाखवते

### 2. `start_podman.bat`
- Podman check करते
- Containers build करते
- Application start करते
- Status दाखवते

### 3. `stop_podman.bat`
- सर्व containers stop करते
- Clean shutdown

### 4. `podman_logs.bat`
- Real-time logs दाखवते
- All services किंवा specific service

---

## 🔍 Podman vs Docker Differences

### Similarities:
- ✅ Same commands (`ps`, `logs`, `exec`, etc.)
- ✅ Same `docker-compose.yml` file works
- ✅ Same container images

### Differences:
- ✅ **No daemon needed** - Podman runs rootless
- ✅ **Better security** - Rootless by default
- ✅ **Compatible** - Can use Docker images

---

## 🔍 Troubleshooting

### Issue 1: Podman Command Not Found

**Solution:**
1. Podman Desktop install करा: https://podman-desktop.io/
2. Computer restart करा
3. CMD/PowerShell restart करा

### Issue 2: Podman Compose Not Found

**Solution:**
```cmd
pip install podman-compose
```

**किंवा Podman Desktop मध्ये Compose support enable करा**

### Issue 3: Port 8008 Already in Use

**Solution:**
1. Find process using port:
   ```cmd
   netstat -ano | findstr :8008
   ```

2. Kill process (replace PID):
   ```cmd
   taskkill /PID <PID> /F
   ```

3. किंवा `docker-compose.yml` मध्ये port change करा

### Issue 4: Build Errors

**Solution:**
```cmd
REM Clean build
podman compose build --no-cache
podman compose up -d
```

### Issue 5: Container Not Starting

**Solution:**
```cmd
REM Check logs
podman compose logs web
podman compose logs worker
podman compose logs redis

REM Restart specific service
podman compose restart web
podman compose restart worker
```

### Issue 6: Permission Errors (Rootless)

**Solution:**
Podman runs rootless by default. If you need root:
```cmd
REM Run as administrator
podman compose up -d
```

---

## 📝 Quick Reference

### Start Application:
```cmd
start_podman.bat
```

### Stop Application:
```cmd
stop_podman.bat
```

### Check Status:
```cmd
check_podman.bat
```

### View Logs:
```cmd
podman_logs.bat
```

### Manual Commands:
```cmd
podman compose up -d          # Start
podman compose down            # Stop
podman compose ps              # Status
podman compose logs -f         # Logs
podman compose restart         # Restart
podman compose build           # Build
```

---

## ✅ Verification Steps

### 1. Podman Installation:
```cmd
podman --version
```
Should show: `podman version X.X.X`

### 2. Podman Compose:
```cmd
podman compose version
```
Should show version number

### 3. Application Running:
```cmd
podman compose ps
```
Should show 3 containers: web, redis, worker

### 4. Access Application:
Open browser: http://localhost:8008

---

## 🎯 Next Steps

1. **Run `check_podman.bat`** to verify Podman installation
2. **Run `start_podman.bat`** to start application
3. **Access** http://localhost:8008

---

## 📚 Additional Resources

- **Podman Desktop:** https://podman-desktop.io/
- **Podman Documentation:** https://docs.podman.io/
- **Podman Compose:** https://github.com/containers/podman-compose

---

**Podman setup complete!** 🐳

**For Docker users:** All `docker-compose.yml` files work with Podman!


