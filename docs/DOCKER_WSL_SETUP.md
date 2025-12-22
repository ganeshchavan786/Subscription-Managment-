# Docker Setup in WSL - Subscription SaaS

## 🐳 WSL मध्ये Docker Setup करण्यासाठी

---

## ✅ Option 1: Docker Desktop (Recommended)

Docker Desktop automatically works with WSL 2 backend.

### Installation:

1. **Download Docker Desktop:**
   - Visit: https://www.docker.com/products/docker-desktop/
   - Download Docker Desktop for Windows

2. **Install Docker Desktop:**
   - Run installer
   - Enable "Use WSL 2 instead of Hyper-V" during installation
   - Restart computer if prompted

3. **Start Docker Desktop:**
   - Open Docker Desktop from Start Menu
   - Wait for Docker to start

4. **Verify in WSL:**
   ```bash
   docker --version
   docker compose version
   ```

---

## ✅ Option 2: Install Docker Directly in WSL

### Step 1: Update WSL

```bash
sudo apt update
sudo apt upgrade -y
```

### Step 2: Install Docker

```bash
# Install prerequisites
sudo apt install -y ca-certificates curl gnupg lsb-release

# Add Docker's official GPG key
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Add Docker repository
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

### Step 3: Start Docker Service

```bash
# Start Docker service
sudo service docker start

# Enable Docker to start on boot
sudo systemctl enable docker
```

### Step 4: Add User to Docker Group (Optional - to run without sudo)

```bash
# Add current user to docker group
sudo usermod -aG docker $USER

# Log out and log back in for changes to take effect
# Or run: newgrp docker
```

### Step 5: Verify Installation

```bash
# Check Docker version
docker --version

# Check Docker Compose version
docker compose version

# Test Docker (without sudo if added to docker group)
docker ps
```

---

## 🚀 After Docker Installation

### Navigate to Project:

```bash
cd "/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas"
```

**Note:** Windows paths in WSL are at `/mnt/d/` (for D: drive)

### Start Application:

```bash
docker compose up -d
```

### Check Status:

```bash
docker compose ps
```

### View Logs:

```bash
docker compose logs -f
```

---

## ⚠️ Important Notes

### Path Conversion:

- **Windows:** `D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas`
- **WSL:** `/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas`

### Docker Desktop vs Direct Installation:

- **Docker Desktop:** Easier setup, GUI management, works with Windows
- **Direct Installation:** More control, Linux-native, requires manual service management

---

## 🔍 Troubleshooting

### Issue 1: "Cannot connect to Docker daemon"

**Solution:**
```bash
# Start Docker service
sudo service docker start

# Check Docker status
sudo service docker status
```

### Issue 2: "Permission denied" when running docker

**Solution:**
```bash
# Add user to docker group
sudo usermod -aG docker $USER

# Log out and log back in
# Or use: newgrp docker
```

### Issue 3: Docker service not starting

**Solution:**
```bash
# Check if Docker is installed
which docker

# Check Docker service
sudo service docker status

# Start Docker manually
sudo service docker start
```

---

## ✅ Verification Checklist

- [ ] Docker installed (Docker Desktop or direct installation)
- [ ] Docker service running
- [ ] `docker --version` works
- [ ] `docker compose version` works
- [ ] `docker ps` shows no errors
- [ ] Navigated to project directory in WSL

---

## 🎯 Quick Start Commands

```bash
# Navigate to project
cd "/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas"

# Start application
docker compose up -d

# Check status
docker compose ps

# View logs
docker compose logs -f web

# Stop application
docker compose down
```

---

## 📚 Additional Resources

- **Docker Desktop:** https://www.docker.com/products/docker-desktop/
- **Docker WSL 2 Backend:** https://docs.docker.com/desktop/wsl/
- **Docker Installation:** https://docs.docker.com/engine/install/ubuntu/

---

**Docker install केल्यानंतर `docker compose up -d` run करा!** 🐳

