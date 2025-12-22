# Docker Hash Sum Mismatch Fix

## ⚠️ Error: Hash Sum Mismatch

This error occurs when Debian package repository has corrupted cache or network issues.

---

## ✅ Solution Applied

### Updated Dockerfile:

1. **Clean apt cache** before update
2. **Add retry logic** with sleep between retries
3. **Use --fix-missing** flag
4. **Use --no-install-recommends** to reduce packages

---

## 🚀 Rebuild Steps

### Step 1: Clean Docker Cache

```bash
# Remove old containers
docker compose down

# Remove build cache (optional)
docker builder prune -f
```

### Step 2: Rebuild

```bash
# Rebuild with no cache
docker compose build --no-cache

# If still fails, try with network retry
docker compose build --no-cache --progress=plain
```

### Step 3: Start Services

```bash
docker compose up -d
```

---

## 🔧 Alternative Solutions

### Option 1: Use Different Base Image

If hash mismatch persists, we can switch to a more stable base:

```dockerfile
FROM python:3.11-bookworm
```

### Option 2: Use Alpine (Smaller, More Stable)

```dockerfile
FROM python:3.11-alpine
RUN apk add --no-cache gcc g++ libffi-dev openssl-dev
```

### Option 3: Manual Retry

Sometimes just retrying works:

```bash
# Retry build
docker compose build --no-cache
```

---

## 🔍 Troubleshooting

### Check Docker Network

```bash
# Test Docker network
docker run --rm alpine ping -c 3 deb.debian.org
```

### Use Different Mirror

We can configure apt to use different mirrors in Dockerfile if needed.

---

## ✅ Expected Output

After fix:

```
[+] Building 45.2s
 => [web 2/7] RUN apt-get clean && rm -rf /var/lib/apt/lists/*...
 => [web 3/7] RUN pip install --upgrade pip setuptools wheel
 => [web 4/7] COPY requirements.txt .
 => [web 5/7] RUN pip install --no-cache-dir --upgrade -r requirements.txt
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

# Clean and rebuild
docker compose down
docker compose build --no-cache

# Start
docker compose up -d

# Check logs
docker compose logs -f
```

---

**Rebuild करा - hash mismatch fix apply केला आहे!** 🐳

