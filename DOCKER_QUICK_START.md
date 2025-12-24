# Docker Quick Start - Single Command

## Windows (PowerShell/CMD)

```bash
docker-run.bat
```

किंवा directly:

```bash
docker-compose up -d --build
```

## Linux/Mac

```bash
chmod +x docker-run.sh
./docker-run.sh
```

किंवा directly:

```bash
docker-compose up -d --build
```

## Application Access

- **URL**: http://localhost:8009
- **Port**: 8009 (mapped to container port 8008)

## Useful Commands

### View Logs
```bash
docker-compose logs -f
```

### Stop All Services
```bash
docker-compose down
```

### Restart Services
```bash
docker-compose restart
```

### View Running Containers
```bash
docker-compose ps
```

### Rebuild After Code Changes
```bash
docker-compose up -d --build
```

## Services Running

1. **Web** (FastAPI application) - Port 8009
2. **Redis** (Job queue) - Port 6379
3. **Worker** (Background jobs) - No exposed port

## Database Persistence

Database file (`subscription_saas.db`) is mounted as a volume, so data persists even after container restart.

## Troubleshooting

### Port Already in Use
If port 8009 is already in use, change it in `docker-compose.yml`:
```yaml
ports:
  - "8010:8008"  # Change 8010 to any available port
```

### Docker Not Running
Make sure Docker Desktop is running before executing the command.

### Build Errors
If build fails, try:
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

