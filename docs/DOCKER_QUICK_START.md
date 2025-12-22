# Docker Quick Start

## 🚀 Quick Commands

### Start Application:

**Docker Compose V2 (New - Default):**
```bash
docker compose up -d
```

**Docker Compose V1 (Old):**
```bash
docker-compose up -d
```

### Stop Application:

**Docker Compose V2:**
```bash
docker compose down
```

**Docker Compose V1:**
```bash
docker-compose down
```

### View Logs:

**Docker Compose V2:**
```bash
docker compose logs -f
```

**Docker Compose V1:**
```bash
docker-compose logs -f
```

### Rebuild After Changes:

**Docker Compose V2:**
```bash
docker compose up -d --build
```

**Docker Compose V1:**
```bash
docker-compose up -d --build
```

---

## 🌐 Access

- **Application:** http://localhost:8008
- **API Docs:** http://localhost:8008/docs

---

## 📊 Services

- **Web:** FastAPI application (port 8008)
- **Redis:** Job queue (port 6379)
- **Worker:** Background job processor

---

## ✅ Check Status

**Docker Compose V2:**
```bash
docker compose ps
```

**Docker Compose V1:**
```bash
docker-compose ps
```

---

## ⚠️ Note

**जर `docker-compose` command नसेल तर:**
- Use `docker compose` (without hyphen) - Docker Compose V2
- Docker Desktop includes Docker Compose V2 by default

**Installation guide:** `docs/DOCKER_INSTALLATION.md`

---

**For detailed guide, see:** `docs/DOCKER_SETUP.md`

