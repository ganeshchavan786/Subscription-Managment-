# 🔧 Quick Fix: Windows Docker Linux Container Issue

## ❌ Error
```
no matching manifest for windows(10.0.19045)/amd64
```

## ✅ Solution: Switch Docker to Linux Containers

### Step 1: Open Docker Desktop
- Find Docker Desktop icon in system tray (bottom right)
- Right-click on Docker icon

### Step 2: Switch to Linux Containers
- Click "Switch to Linux containers..."
- Wait for Docker Desktop to restart (30-60 seconds)

### Step 3: Verify
- Docker icon should show "Docker Desktop is running"
- Icon should have Linux symbol (not Windows)

### Step 4: Run Script Again
```bash
scripts\push_to_ghcr_with_token.bat latest
```

---

## ✅ Alternative: Script Updated with buildx

The script is now updated to use `docker buildx` which handles platform automatically.

**Just run the script again:**
```bash
scripts\push_to_ghcr_with_token.bat latest
```

If buildx is not available, it will fall back to regular build (but you still need Linux containers mode).

---

## 📝 Visual Guide

1. **System Tray** → Find Docker icon
2. **Right-click** → "Switch to Linux containers..."
3. **Wait** for restart
4. **Run script** again

---

## ✅ Status

- ✅ Script updated with buildx support
- ✅ Will try Linux platform automatically
- ⚠️ Still need Linux containers mode for fallback

**Next:** Switch Docker to Linux containers, then run script again!

