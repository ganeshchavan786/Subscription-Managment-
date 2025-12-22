# Docker Installation - Windows

## 🐳 Docker Desktop Install करण्यासाठी

---

## ⚠️ Current Status

**Docker installed नाही आहे.** Docker Desktop install करावे लागेल.

---

## 📥 Installation Steps

### Step 1: Download Docker Desktop

1. **Visit:** https://www.docker.com/products/docker-desktop/
2. **Click:** "Download for Windows"
3. **Save** installer file

### Step 2: Install Docker Desktop

1. **Run** downloaded installer (`Docker Desktop Installer.exe`)
2. **Follow** installation wizard:
   - Accept license agreement
   - Choose installation location
   - Enable WSL 2 (if prompted)
3. **Restart** computer if prompted

### Step 3: Start Docker Desktop

1. **Open** Docker Desktop from Start Menu
2. **Wait** for Docker to start (whale icon in system tray)
3. **Accept** terms of service (first time)

### Step 4: Verify Installation

**PowerShell मध्ये:**

```powershell
# Check Docker version
docker --version

# Check Docker Compose version (V2 - New)
docker compose version

# Check if Docker is running
docker ps
```

**Expected Output:**
```
Docker version 24.0.0, build ...
Docker Compose version v2.20.0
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

## ⚠️ Important Notes

### Docker Compose V2 vs V1:

- **Docker Desktop (New):** Uses `docker compose` (without hyphen) - V2
- **Old Installation:** Uses `docker-compose` (with hyphen) - V1

**आपल्या case मध्ये:**
- Docker Desktop install केल्यानंतर `docker compose` (without hyphen) use करा
- `docker-compose` command काम करणार नाही (V2 मध्ये)

---

## 🚀 After Installation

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
docker compose up -d
```

### 5. Access Application:

- **Application:** http://localhost:8008
- **API Docs:** http://localhost:8008/docs

---

## 📋 System Requirements

- **Windows 10/11** (64-bit)
- **WSL 2** or **Hyper-V** enabled
- **4GB RAM** minimum (8GB recommended)
- **Virtualization enabled** in BIOS

---

## 🔍 Troubleshooting

### Issue 1: "WSL 2 installation is incomplete"

**Solution:**
1. Install WSL 2: https://docs.microsoft.com/en-us/windows/wsl/install
2. Or enable Hyper-V in Windows Features

### Issue 2: "Docker daemon is not running"

**Solution:**
- Start Docker Desktop application
- Wait for Docker to fully start
- Check system tray for Docker icon

### Issue 3: "Virtualization not enabled"

**Solution:**
- Enable virtualization in BIOS
- Enable Hyper-V in Windows Features

---

## ✅ Verification Checklist

- [ ] Docker Desktop downloaded
- [ ] Docker Desktop installed
- [ ] Computer restarted (if prompted)
- [ ] Docker Desktop started
- [ ] `docker --version` works
- [ ] `docker compose version` works
- [ ] `docker ps` shows no errors

---

## 🎯 Next Steps

After Docker Desktop is installed:

1. **Start Docker Desktop**
2. **Wait** for Docker to fully start
3. **Run:** `docker compose up -d`
4. **Access:** http://localhost:8008

---

## 📚 Additional Resources

- **Docker Desktop:** https://www.docker.com/products/docker-desktop/
- **Docker Documentation:** https://docs.docker.com/
- **WSL 2 Installation:** https://docs.microsoft.com/en-us/windows/wsl/install

---

**Docker Desktop install केल्यानंतर `docker compose up -d` run करा!** 🐳

