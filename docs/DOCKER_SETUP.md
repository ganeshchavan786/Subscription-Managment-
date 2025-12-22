# Docker Setup Guide - Subscription SaaS

## 🐳 Docker मध्ये Application Run करण्यासाठी

---

## 📋 Prerequisites

- Docker installed
- Docker Compose installed

### Check Installation:

```bash
docker --version
docker-compose --version
```

---

## 🚀 Quick Start

### Step 1: Build and Start Containers

**Docker Compose V2 (New - Default):**
```bash
docker compose up -d
```

**Docker Compose V1 (Old):**
```bash
docker-compose up -d
```

**Note:** If `docker-compose` command not found, use `docker compose` (without hyphen).

### Step 2: Check Status

```bash
docker-compose ps
```

### Step 3: View Logs

```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f web
docker-compose logs -f worker
docker-compose logs -f redis
```

### Step 4: Access Application

- **Web Application:** http://localhost:8008
- **API Docs:** http://localhost:8008/docs

---

## 🛠️ Build Docker Image

### Build Image Only:

```bash
docker build -t subscription-saas:latest .
```

### Build and Run:

```bash
docker-compose build
docker-compose up -d
```

---

## 📊 Services

### 1. Web Service (FastAPI)
- **Port:** 8008
- **Container:** subscription-saas
- **Purpose:** Main application server

### 2. Redis Service
- **Port:** 6379
- **Container:** subscription-saas-redis
- **Purpose:** Job queue for background tasks

### 3. Worker Service
- **Container:** subscription-saas-worker
- **Purpose:** Process background jobs (emails, reports, CSV imports)

---

## 🔧 Configuration

### Environment Variables

Create `.env` file (optional):

```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///./subscription_saas.db
REDIS_URL=redis://redis:6379/0
```

### Volumes

- **Database:** `./subscription_saas.db` → `/app/subscription_saas.db`
- **Uploads:** `./uploads` → `/app/uploads`
- **Redis Data:** `redis-data` volume

---

## 🎯 Common Commands

### Start Services:

**Docker Compose V2:**
```bash
docker compose up -d
```

**Docker Compose V1:**
```bash
docker-compose up -d
```

### Stop Services:

**Docker Compose V2:**
```bash
docker compose down
```

**Docker Compose V1:**
```bash
docker-compose down
```

### Restart Services:

**Docker Compose V2:**
```bash
docker compose restart
```

**Docker Compose V1:**
```bash
docker-compose restart
```

### Rebuild After Code Changes:

**Docker Compose V2:**
```bash
docker compose up -d --build
```

**Docker Compose V1:**
```bash
docker-compose up -d --build
```

### View Logs:

**Docker Compose V2:**
```bash
docker compose logs -f web
```

**Docker Compose V1:**
```bash
docker-compose logs -f web
```

### Execute Commands in Container:

**Docker Compose V2:**
```bash
# Web container
docker compose exec web bash

# Worker container
docker compose exec worker bash
```

**Docker Compose V1:**
```bash
# Web container
docker-compose exec web bash

# Worker container
docker-compose exec worker bash
```

### Check Container Status:

**Docker Compose V2:**
```bash
docker compose ps
```

**Docker Compose V1:**
```bash
docker-compose ps
```

---

## 🔍 Troubleshooting

### Issue 1: Port Already in Use

**Solution:**
```bash
# Change port in docker-compose.yml
ports:
  - "8009:8008"  # Use different host port
```

### Issue 2: Database Not Persisting

**Solution:**
- Check volume mount in `docker-compose.yml`
- Ensure `./subscription_saas.db` exists or will be created

### Issue 3: Worker Not Processing Jobs

**Solution:**
```bash
# Check worker logs
docker-compose logs worker

# Restart worker
docker-compose restart worker
```

### Issue 4: Redis Connection Error

**Solution:**
```bash
# Check Redis is running
docker-compose ps redis

# Restart Redis
docker-compose restart redis
```

---

## 📦 Production Deployment

### Build for Production:

```bash
docker build -t subscription-saas:production .
```

### Run with Production Settings:

```bash
docker run -d \
  -p 8008:8008 \
  -v $(pwd)/subscription_saas.db:/app/subscription_saas.db \
  -v $(pwd)/uploads:/app/uploads \
  -e SECRET_KEY=your-production-secret-key \
  subscription-saas:production
```

---

## 🔄 Update Application

### After Code Changes:

```bash
# Rebuild and restart
docker-compose up -d --build
```

### Database Migrations:

```bash
# Access container
docker-compose exec web bash

# Run migrations (if any)
python -m app.database
```

---

## 🧹 Cleanup

### Stop and Remove Containers:

```bash
docker-compose down
```

### Remove Containers, Networks, and Volumes:

```bash
docker-compose down -v
```

### Remove Images:

```bash
docker rmi subscription-saas:latest
```

---

## ✅ Health Check

### Check All Services:

```bash
# Web service
curl http://localhost:8008/

# Redis (Docker Compose V2)
docker compose exec redis redis-cli ping
# OR (Docker Compose V1)
docker-compose exec redis redis-cli ping
# Should return: PONG

# Worker (Docker Compose V2)
docker compose logs worker | tail -20
# OR (Docker Compose V1)
docker-compose logs worker | tail -20
```

---

## 📝 Notes

1. **Database Persistence:** Database file is mounted as volume, so data persists across container restarts.

2. **Uploads:** Upload directory is mounted, so uploaded files persist.

3. **Redis Data:** Redis data is stored in a named volume `redis-data`.

4. **Hot Reload:** For development, you can mount code as volume for hot reload (not included in current setup for stability).

---

## 🎉 Summary

**Quick Commands (Docker Compose V2):**

```bash
# Start
docker compose up -d

# Stop
docker compose down

# Logs
docker compose logs -f

# Rebuild
docker compose up -d --build
```

**Quick Commands (Docker Compose V1):**

```bash
# Start
docker-compose up -d

# Stop
docker-compose down

# Logs
docker-compose logs -f

# Rebuild
docker-compose up -d --build
```

**Access:** http://localhost:8008

---

**Docker setup complete!** 🐳

