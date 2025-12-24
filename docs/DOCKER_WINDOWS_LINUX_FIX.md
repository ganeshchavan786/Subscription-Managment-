# 🔧 Docker Windows Linux Container Fix

## Problem
```
no matching manifest for windows(10.0.19045)/amd64 in the manifest list entries
```

This happens when Docker on Windows tries to build Linux images but is in Windows container mode.

---

## ✅ Solution 1: Switch to Linux Containers (Recommended)

### Step 1: Open Docker Desktop
- Right-click Docker Desktop icon in system tray
- Select "Switch to Linux containers..."

### Step 2: Wait for Switch
- Docker Desktop will restart
- Icon should show "Docker Desktop is running" with Linux icon

### Step 3: Try Build Again
```bash
scripts\push_to_ghcr_with_token.bat latest
```

---

## ✅ Solution 2: Use Docker Buildx (Already Updated in Script)

The script now uses `docker buildx` which handles platform automatically:

```bash
docker buildx build --platform linux/amd64 -t IMAGE_NAME --load .
```

**The script is already updated!** Just run it again.

---

## ✅ Solution 3: Enable WSL2 Backend

### Step 1: Install WSL2
```powershell
wsl --install
```

### Step 2: Configure Docker Desktop
- Docker Desktop → Settings → General
- Check "Use the WSL 2 based engine"
- Apply & Restart

---

## 🔍 Check Current Mode

```bash
# Check Docker OS
docker version --format "{{.Server.Os}}"

# Should show: linux (not windows)
```

---

## 📝 Quick Fix Commands

### Option A: Switch Container Mode
1. Docker Desktop → Switch to Linux containers
2. Run script again

### Option B: Use Updated Script
The script is already updated with buildx support. Just run:
```bash
scripts\push_to_ghcr_with_token.bat latest
```

### Option C: Manual Build with Platform
```bash
docker buildx build --platform linux/amd64 -t ghcr.io/ganeshchavan786/subscription-managment:latest --load .
docker push ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## ✅ Status

- ✅ Script updated with buildx support
- ✅ Will automatically use Linux platform
- ✅ Ready to try again!

---

**Next Step:** Run the script again - it should work now!

