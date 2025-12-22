# 🚀 Docker/Podman Update - Quick Reference

## ⚡ One-Command Update

### Podman:
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down && podman compose build --no-cache && podman compose up -d
```

### Docker:
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
docker compose down && docker compose build --no-cache && docker compose up -d
```

---

## 🎯 Using Batch Scripts (Easiest)

### Quick Update (One Command):
```cmd
.\tools\quick_update_podman.bat
# किंवा
.\tools\quick_update_docker.bat
```

### Detailed Update (Step-by-Step):
```cmd
.\tools\update_podman.bat
# किंवा
.\tools\update_docker.bat
```

---

## 📋 When to Update

Update करा जेव्हा:
- ✅ नवीन features add केले
- ✅ Code changes केले
- ✅ `requirements.txt` update केले
- ✅ Configuration changes केले
- ✅ Bug fixes केले
- ✅ New release तयार करता

---

## 🔄 Update Flow (Simple)

```
1. Code Changes Made
   ↓
2. Stop Containers
   podman compose down
   ↓
3. Rebuild Images
   podman compose build --no-cache
   ↓
4. Start Containers
   podman compose up -d
   ↓
5. Verify
   podman compose ps
   podman compose logs -f web
   ↓
6. Test
   http://localhost:8008
```

---

## ✅ Verification Commands

```bash
# Check status
podman compose ps

# View logs
podman compose logs -f web

# Test application
curl http://localhost:8008
start http://localhost:8008
```

---

## 📚 Full Documentation

Complete guide: `docs/DOCKER_UPDATE_WORKFLOW.md`

---

**Quick Tip:** Always use `--no-cache` flag to ensure fresh build with latest code!

