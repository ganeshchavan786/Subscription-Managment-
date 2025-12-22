# Docker Installation Guide

## 🐳 Docker Install करण्यासाठी

---

## ✅ Check Installation

### Step 1: Docker Check करा

```powershell
docker --version
```

**Expected Output:**
```
Docker version 24.0.0 or higher
```

### Step 2: Docker Compose Check करा

**Option A: Docker Compose V2 (New - Recommended)**
```powershell
docker compose version
```

**Option B: Docker Compose V1 (Old)**
```powershell
docker-compose --version
```

---

## 📥 Installation Steps

### Windows मध्ये Docker Install करण्यासाठी:

1. **Download Docker Desktop:**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download Docker Desktop for Windows
   - Run installer

2. **Install Docker Desktop:**
   - Run downloaded installer
   - Follow installation wizard
   - Restart computer if prompted

3. **Start Docker Desktop:**
   - Open Docker Desktop from Start Menu
   - Wait for Docker to start (whale icon in system tray)

4. **Verify Installation:**
   ```powershell
   docker --version
   docker compose version
   ```

---

## 🔧 Docker Compose Commands

### Docker Compose V2 (New - Default in Docker Desktop):

```powershell
# Start services
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f

# Rebuild
docker compose up -d --build
```

### Docker Compose V1 (Old - If installed separately):

```powershell
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild
docker-compose up -d --build
```

---

## ⚠️ Common Issues

### Issue 1: "docker-compose: command not found"

**Solution:**
- Use `docker compose` (without hyphen) - Docker Compose V2
- Or install Docker Desktop (includes Docker Compose)

### Issue 2: "Docker daemon is not running"

**Solution:**
- Start Docker Desktop application
- Wait for Docker to fully start
- Check system tray for Docker icon

### Issue 3: "WSL 2 installation is incomplete"

**Solution:**
- Install WSL 2: https://docs.microsoft.com/en-us/windows/wsl/install
- Or use Docker Desktop with Hyper-V backend

---

## 🚀 Quick Start After Installation

### 1. Start Docker Desktop

### 2. Verify Docker is Running:

```powershell
docker ps
```

### 3. Navigate to Project:

```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### 4. Start Application:

```powershell
# Docker Compose V2
docker compose up -d

# OR Docker Compose V1
docker-compose up -d
```

---

## 📋 System Requirements

- **Windows 10/11** (64-bit)
- **WSL 2** or **Hyper-V**
- **4GB RAM** minimum (8GB recommended)
- **Virtualization enabled** in BIOS

---

## ✅ Verification Checklist

- [ ] Docker Desktop installed
- [ ] Docker Desktop running
- [ ] `docker --version` works
- [ ] `docker compose version` works (or `docker-compose --version`)
- [ ] `docker ps` shows no errors

---

## 🎯 Next Steps

After Docker is installed:

1. **Start Docker Desktop**
2. **Run:** `docker compose up -d` (or `docker-compose up -d`)
3. **Access:** http://localhost:8008

---

**For detailed Docker setup, see:** `docs/DOCKER_SETUP.md`

