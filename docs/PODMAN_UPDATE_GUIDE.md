# 🔄 Podman Update Guide - भविष्यात Changes कसे Update करावे

## 📋 Overview

जेव्हा तुम्ही code मध्ये changes करता, तेव्हा Podman containers update करणे आवश्यक आहे. या guide मध्ये वेगवेगळ्या scenarios साठी सोप्या पद्धती आहेत.

---

## 🎯 Quick Decision Tree

```
┌─────────────────────────────────────────┐
│        CODE CHANGES MADE                 │
└──────────────┬──────────────────────────┘
               │
       ┌───────┴────────┐
       │                │
   ┌───▼───┐      ┌─────▼─────┐
   │  JS/  │      │  Python/  │
   │  CSS  │      │  Config   │
   └───┬───┘      └─────┬─────┘
       │                │
   ┌───▼──────────┐ ┌───▼──────────┐
   │  Restart     │ │  Rebuild      │
   │  Only        │ │  Required     │
   └──────────────┘ └───────────────┘
```

---

## 🚀 Method 1: JavaScript/CSS Changes (सर्वात वेगवान)

**केव्हा वापरावे:**
- `static/js/*.js` files मध्ये changes
- `static/css/*.css` files मध्ये changes
- HTML templates मध्ये changes

**Command:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose restart web
```

**किंवा Script वापरा:**
```powershell
.\tools\restart_server.bat
```

**⏱️ Time:** 5-10 seconds

**✅ Advantage:** Static files volume mount केलेले आहेत, म्हणून rebuild नाही लागत!

---

## 🔨 Method 2: Python Code Changes (Rebuild आवश्यक)

**केव्हा वापरावे:**
- `app/*.py` files मध्ये changes
- `requirements.txt` मध्ये changes
- `Dockerfile` मध्ये changes
- Database models मध्ये changes

**Commands:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build
podman compose up -d
```

**किंवा Script वापरा:**
```powershell
.\tools\rebuild_podman.bat
```

**⏱️ Time:** 2-5 minutes (cache वापरल्यास)

**✅ Advantage:** सर्व changes reflect होतील

---

## 🔄 Method 3: Complete Rebuild (Fresh Start)

**केव्हा वापरावे:**
- SSL/Network errors आल्यास
- Cache corruption झाल्यास
- Complete clean build हवी असल्यास

**Commands:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build --no-cache
podman compose up -d
```

**किंवा Script वापरा:**
```powershell
.\tools\quick_update_podman.bat
```

**⏱️ Time:** 5-10 minutes

**⚠️ Note:** हे जास्त वेळ घेते, पण complete fresh build देते

---

## 📝 Step-by-Step Workflow

### Scenario 1: Dashboard JavaScript Fix

```powershell
# 1. Code change करा (static/js/dashboard.js)
# 2. Restart करा
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose restart web

# 3. Test करा
# Browser: http://localhost:8008/dashboard
```

### Scenario 2: New Python Feature

```powershell
# 1. Code change करा (app/controllers/*.py)
# 2. Rebuild करा
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build
podman compose up -d

# 3. Test करा
# Browser: http://localhost:8008
```

### Scenario 3: New Dependency Added

```powershell
# 1. requirements.txt update करा
# 2. Complete rebuild करा
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
podman compose down
podman compose build --no-cache
podman compose up -d

# 3. Test करा
```

---

## 🛠️ Available Scripts

| Script | Purpose | When to Use |
|--------|---------|-------------|
| `tools\rebuild_podman.bat` | Rebuild with cache | Python code changes |
| `tools\quick_update_podman.bat` | Complete rebuild | Fresh build needed |
| `tools\start_podman.bat` | Start containers | First time or after stop |
| `tools\stop_podman.bat` | Stop containers | Stop services |
| `tools\restart_server.bat` | Restart local dev | Local Python server |

---

## ✅ Verification Steps

Rebuild नंतर नेहमी verify करा:

```powershell
# 1. Check containers status
podman compose ps

# 2. Check logs
podman compose logs -f web

# 3. Test application
# Browser: http://localhost:8008
```

**Expected Output:**
```
NAME                       STATUS          PORTS
subscription-saas          Up X seconds    0.0.0.0:8008->8008/tcp
subscription-saas-redis    Up X seconds    0.0.0.0:6379->6379/tcp
subscription-saas-worker   Up X seconds    8008/tcp
```

---

## 🔍 Troubleshooting

### Issue 1: Build Failed - SSL Error

**Solution:**
```powershell
# Retry with --no-cache
podman compose build --no-cache
```

### Issue 2: Port Already in Use

**Solution:**
```powershell
# Stop all containers first
podman compose down

# Check what's using port 8008
netstat -ano | findstr :8008

# Kill process if needed, then restart
podman compose up -d
```

### Issue 3: Changes Not Reflecting

**For JavaScript/CSS:**
- Static files volume mount check करा (`docker-compose.yml`)
- Browser cache clear करा (Ctrl+Shift+R)

**For Python:**
- Rebuild करा (Method 2 वापरा)
- Logs check करा: `podman compose logs -f web`

---

## 📚 Quick Reference

### Most Common Workflow

```powershell
# JavaScript/CSS changes
podman compose restart web

# Python code changes  
podman compose down && podman compose build && podman compose up -d

# Check status
podman compose ps
```

---

## 🎯 Summary

1. **JavaScript/CSS changes** → `podman compose restart web` (5 seconds)
2. **Python changes** → `podman compose down && podman compose build && podman compose up -d` (2-5 minutes)
3. **Complete rebuild** → `podman compose build --no-cache` (5-10 minutes)

**💡 Tip:** Static files volume mount केलेले आहेत, म्हणून JavaScript changes साठी rebuild नाही लागत!

---

## 📞 Need Help?

जर काही problem आली तर:
1. Logs check करा: `podman compose logs -f web`
2. Status check करा: `podman compose ps`
3. Documentation: `docs/DOCKER_UPDATE_WORKFLOW.md`

