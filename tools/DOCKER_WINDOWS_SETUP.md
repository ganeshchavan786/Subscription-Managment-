# 🐳 Docker Windows Setup Guide

## ⚠️ Current Status

**Docker command not found** - Docker Desktop install करणे आवश्यक आहे किंवा Docker Desktop start करणे आवश्यक आहे.

---

## 📥 Step 1: Docker Desktop Install करा

### Option 1: Download from Official Website

1. **Download Docker Desktop:**
   - Visit: https://www.docker.com/products/docker-desktop
   - Click "Download for Windows"
   - Download `Docker Desktop Installer.exe`

2. **Install Docker Desktop:**
   - Run the installer
   - Follow installation wizard
   - **Important:** Restart computer if prompted

3. **Start Docker Desktop:**
   - Open Docker Desktop from Start Menu
   - Wait for Docker to start (system tray मध्ये icon दिसेल)
   - Status should show "Docker Desktop is running"

---

## ✅ Step 2: Docker Check करा

### Method 1: Batch Script (Easy)

**Double-click करा:**
```
check_docker.bat
```

### Method 2: Manual Check

**CMD मध्ये:**
```cmd
docker --version
docker compose version
docker ps
```

**Expected Output:**
```
Docker version 24.0.0, build abc123
Docker Compose version v2.20.0
CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES
```

---

## 🚀 Step 3: Application Start करा

### Method 1: Batch Script (Easy - Recommended)

**Double-click करा:**
```
start_docker.bat
```

हे script automatically:
- Docker check करेल
- Docker Compose V2 किंवा V1 detect करेल
- Containers build करेल
- Application start करेल

### Method 2: Manual Commands

**CMD मध्ये project directory मध्ये:**

```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

REM Try Docker Compose V2 first
docker compose up -d --build

REM If V2 not available, use V1
docker-compose up -d --build
```

---

## 📊 Step 4: Check Status

### Method 1: Batch Script

**Double-click करा:**
```
check_docker.bat
```

### Method 2: Manual Command

```cmd
docker compose ps
# OR
docker-compose ps
```

**Expected Output:**
```
NAME                        STATUS         PORTS
subscription-saas           Up             0.0.0.0:8008->8008/tcp
subscription-saas-redis     Up             0.0.0.0:6379->6379/tcp
subscription-saas-worker    Up
```

---

## 📋 View Logs

### Method 1: Batch Script

**Double-click करा:**
```
docker_logs.bat
```

**किंवा specific service साठी:**
```
docker_logs.bat web
docker_logs.bat worker
docker_logs.bat redis
```

### Method 2: Manual Command

```cmd
REM All services
docker compose logs -f

REM Specific service
docker compose logs -f web
docker compose logs -f worker
docker compose logs -f redis
```

---

## 🛑 Stop Application

### Method 1: Batch Script

**Double-click करा:**
```
stop_docker.bat
```

### Method 2: Manual Command

```cmd
docker compose down
# OR
docker-compose down
```

---

## 🌐 Access Application

After starting containers:

- **Web Application:** http://localhost:8008
- **API Documentation:** http://localhost:8008/docs
- **Admin Dashboard:** http://localhost:8008/admin

---

## 🔧 Available Batch Scripts

### 1. `check_docker.bat`
- Docker installation check करते
- Docker Desktop running आहे का तपासते
- Current containers दाखवते

### 2. `start_docker.bat`
- Docker check करते
- Containers build करते
- Application start करते
- Status दाखवते

### 3. `stop_docker.bat`
- सर्व containers stop करते
- Clean shutdown

### 4. `docker_logs.bat`
- Real-time logs दाखवते
- All services किंवा specific service

---

## 🔍 Troubleshooting

### Issue 1: Docker Command Not Found

**Solution:**
1. Docker Desktop install करा
2. Computer restart करा
3. Docker Desktop start करा
4. CMD/PowerShell restart करा

### Issue 2: Docker Desktop Not Starting

**Solution:**
1. Check system requirements:
   - Windows 10 64-bit: Pro, Enterprise, or Education (Build 15063 or later)
   - OR Windows 11 64-bit
   - WSL 2 enabled
   - Virtualization enabled in BIOS

2. Enable WSL 2:
   ```cmd
   wsl --install
   ```

3. Restart computer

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
docker compose build --no-cache
docker compose up -d
```

### Issue 5: Container Not Starting

**Solution:**
```cmd
REM Check logs
docker compose logs web
docker compose logs worker
docker compose logs redis

REM Restart specific service
docker compose restart web
docker compose restart worker
```

---

## 📝 Quick Reference

### Start Application:
```cmd
start_docker.bat
```

### Stop Application:
```cmd
stop_docker.bat
```

### Check Status:
```cmd
check_docker.bat
```

### View Logs:
```cmd
docker_logs.bat
```

### Manual Commands:
```cmd
docker compose up -d          # Start
docker compose down            # Stop
docker compose ps              # Status
docker compose logs -f         # Logs
docker compose restart         # Restart
```

---

## ✅ Verification Steps

### 1. Docker Installation:
```cmd
docker --version
```
Should show: `Docker version XX.X.X`

### 2. Docker Desktop Running:
```cmd
docker ps
```
Should show running containers (empty list is OK if no containers running)

### 3. Application Running:
```cmd
docker compose ps
```
Should show 3 containers: web, redis, worker

### 4. Access Application:
Open browser: http://localhost:8008

---

## 🎯 Next Steps

1. **Install Docker Desktop** (if not installed)
2. **Start Docker Desktop**
3. **Run `check_docker.bat`** to verify
4. **Run `start_docker.bat`** to start application
5. **Access** http://localhost:8008

---

**Docker setup complete!** 🐳

**For more details, see:** `DOCKER_QUICK_START.md`


