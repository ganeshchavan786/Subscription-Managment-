# ⚡ Running Both Podman & Local Dev - Quick Start

## 🚀 One-Command Start

### Terminal 1: Podman (Port 8008)
```cmd
.\tools\start_podman.bat
```
**Access:** http://localhost:8008

### Terminal 2: Local Dev (Port 8009)
```cmd
.\tools\start_local_dev_port_8009.bat
```
**Access:** http://localhost:8009

---

## 📊 Ports

| Service | Port | URL |
|---------|------|-----|
| Podman Web | 8008 | http://localhost:8008 |
| Local Dev | 8009 | http://localhost:8009 |
| Redis | 6379 | Shared (Podman) |

---

## ✅ Benefits

- ✅ **Podman (8008):** Production-like testing
- ✅ **Local Dev (8009):** Fast development with hot-reload
- ✅ **Shared Redis:** Background jobs work for both
- ✅ **Compare:** Test in both environments side-by-side

---

## 🔄 Workflow

```
1. Make code changes
   ↓
2. Test in Local Dev (8009) - Instant hot-reload
   ↓
3. Verify in Podman (8008) - Production-like
   ↓
4. Compare results
```

---

## 📚 Full Guide

Complete documentation: `docs/RUNNING_BOTH_ENVIRONMENTS.md`

---

**Tip:** Use Local Dev for fast iteration, Podman for production verification!

