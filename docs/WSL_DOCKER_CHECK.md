# WSL मध्ये Docker Check करण्यासाठी

## 🔍 VS Code WSL Terminal मध्ये Check करा

---

## Step 1: VS Code मध्ये WSL Terminal Open करा

1. **VS Code मध्ये:** `Ctrl + ~` (Terminal open करण्यासाठी)
2. **Terminal dropdown:** Click करा
3. **Select:** "WSL" or "Ubuntu" terminal

---

## Step 2: Docker Check करा

### Check Docker Version:

```bash
docker --version
```

### Check Docker Compose:

```bash
docker compose version
```

### Check Docker Service:

```bash
sudo service docker status
```

---

## Step 3: Navigate to Project

```bash
cd "/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas"
```

**Note:** Windows `D:\` drive WSL मध्ये `/mnt/d/` आहे

---

## Step 4: Run Application

```bash
docker compose up -d
```

---

## ⚠️ जर Docker Install नसेल तर:

### Option A: Docker Desktop Install करा (Easier)

1. Download: https://www.docker.com/products/docker-desktop/
2. Install with WSL 2 backend
3. Restart VS Code

### Option B: WSL मध्ये Direct Install करा

See: `docs/DOCKER_WSL_SETUP.md`

---

## ✅ Expected Output

```bash
$ docker --version
Docker version 24.0.0, build ...

$ docker compose version
Docker Compose version v2.20.0

$ docker compose up -d
[+] Running 3/3
 ✔ Container subscription-saas-redis-1  Started
 ✔ Container subscription-saas-web-1    Started
 ✔ Container subscription-saas-worker-1  Started
```

---

**VS Code WSL terminal मध्ये check करा!** 🐳

