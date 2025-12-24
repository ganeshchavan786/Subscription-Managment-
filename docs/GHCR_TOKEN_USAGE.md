# 🔐 GHCR Token Usage Guide

## Where to Use Your GitHub Personal Access Token (PAT)

### Step 1: Login to GHCR using Token

**Windows (PowerShell/CMD):**
```bash
docker login ghcr.io -u ganeshchavan786
```

**When prompted for password:**
- Paste your GitHub PAT token (not your GitHub password!)

---

### Step 2: Verify Login

```bash
docker login ghcr.io -u ganeshchavan786 --password-stdin
```

Or check if already logged in:
```bash
cat ~/.docker/config.json
```

---

### Step 3: Build & Push Image

**Option A: Using Script (Easiest)**
```bash
# Windows
scripts\push_to_ghcr.bat latest
```

**Option B: Manual Commands**
```bash
# Build image
docker build -t ghcr.io/ganeshchavan786/subscription-managment:latest .

# Push image
docker push ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## 🔑 Token Usage Locations

### 1. **Docker Login (Manual Push)**
```bash
docker login ghcr.io -u ganeshchavan786
# Password: [Paste your PAT here]
```

### 2. **GitHub Actions (Automatic - No Token Needed!)**
GitHub Actions uses `GITHUB_TOKEN` automatically - **no manual token needed!**

### 3. **Environment Variable (Optional)**
```bash
# Windows PowerShell
$env:DOCKER_PASSWORD = "your_pat_token_here"
echo $env:DOCKER_PASSWORD | docker login ghcr.io -u ganeshchavan786 --password-stdin

# Linux/Mac
echo "your_pat_token_here" | docker login ghcr.io -u ganeshchavan786 --password-stdin
```

---

## 📝 Complete Manual Push Flow

### Step-by-Step:

1. **Open Terminal/PowerShell**

2. **Login with Token:**
   ```bash
   docker login ghcr.io -u ganeshchavan786
   ```
   - When asked for password: **Paste your PAT token**

3. **Build Image:**
   ```bash
   docker build -t ghcr.io/ganeshchavan786/subscription-managment:latest .
   ```

4. **Push Image:**
   ```bash
   docker push ghcr.io/ganeshchavan786/subscription-managment:latest
   ```

5. **Verify:**
   - Check: https://github.com/ganeshchavan786?tab=packages
   - Image should be visible as `subscription-managment`

---

## ⚠️ Important Notes

- **Token is like a password** - Never commit it to code!
- **Token permissions needed:** `write:packages`
- **Token location:** GitHub → Settings → Developer Settings → Personal Access Tokens
- **Token format:** `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

---

## 🚀 Quick Reference

```bash
# 1. Login (use token as password)
docker login ghcr.io -u ganeshchavan786

# 2. Build
docker build -t ghcr.io/ganeshchavan786/subscription-managment:latest .

# 3. Push
docker push ghcr.io/ganeshchavan786/subscription-managment:latest
```

---

## ✅ Success Check

After push, verify:
```bash
# Pull test (anyone can pull public images)
docker pull ghcr.io/ganeshchavan786/subscription-managment:latest
```

Or check on GitHub:
- https://github.com/ganeshchavan786?tab=packages

---

**Token Usage:** Only for manual `docker login` command!  
**GitHub Actions:** Uses automatic token - no manual setup needed!

