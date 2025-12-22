# ⚡ Podman Update - Quick Reference

## 🎯 भविष्यात Changes Update करण्यासाठी

### ✅ JavaScript/CSS Changes (5 seconds)
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose restart web
```
**किंवा:** `.\tools\restart_server.bat`

---

### ✅ Python Code Changes (2-5 minutes)
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build
podman compose up -d
```
**किंवा:** `.\tools\rebuild_podman.bat`

---

### ✅ Complete Rebuild (5-10 minutes)
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build --no-cache
podman compose up -d
```
**किंवा:** `.\tools\quick_update_podman.bat`

---

## 📋 Decision Guide

| Change Type | Command | Time |
|------------|---------|------|
| `static/js/*.js` | `podman compose restart web` | 5 sec |
| `static/css/*.css` | `podman compose restart web` | 5 sec |
| `templates/*.html` | `podman compose restart web` | 5 sec |
| `app/*.py` | `podman compose down && podman compose build && podman compose up -d` | 2-5 min |
| `requirements.txt` | `podman compose build --no-cache` | 5-10 min |
| `Dockerfile` | `podman compose build --no-cache` | 5-10 min |

---

## ✅ Verify After Update

```powershell
# Check status
podman compose ps

# Check logs
podman compose logs -f web

# Test in browser
# http://localhost:8008
```

---

## 💡 Important Notes

1. **Static files volume mount केलेले आहेत** - JavaScript/CSS changes साठी rebuild नाही लागत!
2. **Python changes साठी rebuild आवश्यक** - `podman compose build` करा
3. **SSL errors आल्यास** - `--no-cache` वापरा किंवा retry करा

---

**📚 Full Guide:** `docs/PODMAN_UPDATE_GUIDE.md`

