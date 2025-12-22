# Quick Start Guide

## 🚀 Start Server (Network Access)

### PowerShell:
```powershell
.\restart_server.bat
```

### Command Prompt (CMD):
```cmd
restart_server.bat
```

### Manual Start:
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

---

## 🌐 Access URLs

- **Local:** `http://127.0.0.1:8008` or `http://localhost:8008`
- **Network:** `http://192.168.0.149:8008`
- **Mobile (same Wi-Fi):** `http://192.168.0.149:8008`

---

## ✅ Verify Server Started

Look for this in terminal:
```
INFO:     Uvicorn running on http://0.0.0.0:8008
```

**Important:** Must show `0.0.0.0:8008`, NOT `127.0.0.1:8008`

---

## 🔧 Troubleshooting

### If connection refused:
1. Check if server is running: `netstat -ano | findstr :8008`
2. Should show: `TCP    0.0.0.0:8008` (NOT `127.0.0.1:8008`)
3. If wrong, stop server and restart with `.\restart_server.bat`

---

**Happy Coding!** 🎉

