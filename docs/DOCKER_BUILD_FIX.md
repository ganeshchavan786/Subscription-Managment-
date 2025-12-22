# Docker Build Fix - Dependency Resolution

## 🔧 Fixed Issues

### Changes Made:

1. **Updated `requirements.txt`:**
   - Changed `cryptography>=46.0.0` to `cryptography>=41.0.0` (more compatible)

2. **Updated `Dockerfile`:**
   - Added system dependencies: `g++`, `libffi-dev`, `libssl-dev` (needed for cryptography)
   - Added pip upgrade step before installing requirements
   - Added `--upgrade` flag to pip install

---

## 🚀 Rebuild Docker Images

### Step 1: Clean Previous Builds (Optional)

```bash
# Remove old containers
docker compose down

# Remove old images (optional)
docker compose rm -f
docker rmi subscriptionsaas-web subscriptionsaas-worker 2>/dev/null || true
```

### Step 2: Rebuild with No Cache

```bash
# Rebuild all images from scratch
docker compose build --no-cache

# Or rebuild specific service
docker compose build --no-cache web
docker compose build --no-cache worker
```

### Step 3: Start Services

```bash
docker compose up -d
```

---

## 🔍 If Still Getting Errors

### Option 1: Check Specific Dependency

```bash
# Test requirements locally first (in WSL)
cd "/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas"
pip install --upgrade pip setuptools wheel
pip install cryptography
```

### Option 2: Use More Flexible Versions

If still having issues, we can make versions more flexible:

```txt
cryptography>=41.0.0,<50.0.0
```

### Option 3: Install Dependencies One by One

We can split requirements.txt into multiple steps in Dockerfile to identify the problematic package.

---

## ✅ Expected Output

After successful build:

```bash
$ docker compose build --no-cache
[+] Building 120.5s
[+] Building 15.2s (10/10) FINISHED
 => [web internal] load build definition from Dockerfile
 => [worker internal] load build definition from Dockerfile
 => => transferring dockerfile: 2B
 => [web 1/7] FROM docker.io/library/python:3.11-slim
 => [web 2/7] RUN apt-get update && apt-get install -y...
 => [web 3/7] RUN pip install --upgrade pip setuptools wheel
 => [web 4/7] COPY requirements.txt .
 => [web 5/7] RUN pip install --no-cache-dir --upgrade -r requirements.txt
 => [web 6/7] COPY . .
 => [web 7/7] RUN mkdir -p uploads static/css static/js templates/emails
 => [worker] similar steps...
[+] Running 3/3
 ✔ Container subscription-saas-redis-1  Started
 ✔ Container subscription-saas-web-1    Started
 ✔ Container subscription-saas-worker-1  Started
```

---

## 🎯 Quick Commands

```bash
# Navigate to project
cd "/mnt/d/Project/Katara Dental/TDL/Pramit/SubscriptionSaas"

# Rebuild everything
docker compose build --no-cache

# Start services
docker compose up -d

# Check logs
docker compose logs -f
```

---

**Rebuild करा आणि result share करा!** 🐳

