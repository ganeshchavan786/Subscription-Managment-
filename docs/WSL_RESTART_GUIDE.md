# WSL Ubuntu - Server Restart Guide

## 🔄 WSL मध्ये Server Restart करण्यासाठी

---

## ✅ WSL-Compatible Script Created

### New File: `restart_server.sh`

WSL Ubuntu मध्ये server restart करण्यासाठी bash script तयार केला आहे.

---

## 🚀 Usage

### Method 1: Direct Command (WSL Terminal)

```bash
# WSL Ubuntu terminal मध्ये:
./restart_server.sh
```

### Method 2: From Windows (WSL Command)

```bash
# Windows PowerShell/CMD मध्ये:
wsl bash restart_server.sh
```

---

## 📋 What the Script Does

1. **Existing Process Stop करते:**
   - Port 8008 वर चालणारा process शोधते
   - तो kill करते

2. **2 seconds Wait करते:**
   - Port free होण्यासाठी

3. **Server Start करते:**
   - `--host 0.0.0.0` - Network access साठी
   - `--port 8008` - Port 8008
   - `--reload` - Hot reload enabled

---

## 🔧 Setup (First Time Only)

### Make Script Executable:

```bash
# WSL Ubuntu terminal मध्ये:
chmod +x restart_server.sh
```

---

## ⚡ Quick Commands

### Start Server (WSL):

```bash
# WSL terminal मध्ये:
./restart_server.sh
```

### Or Use Existing Script:

```bash
# Simple start (if no process running):
./run.sh
```

---

## 🎯 WSL vs Windows Scripts

### Windows (Batch Files):
- ❌ `restart_server.bat` - Windows only
- ❌ `run.bat` - Windows only

### WSL Ubuntu (Bash Scripts):
- ✅ `restart_server.sh` - WSL/Ubuntu
- ✅ `run.sh` - WSL/Ubuntu

---

## 📊 Script Features

### `restart_server.sh`:
- ✅ Finds process on port 8008
- ✅ Kills existing process
- ✅ Waits 2 seconds
- ✅ Starts server with `--host 0.0.0.0`
- ✅ Enables hot reload (`--reload`)
- ✅ Auto-activates venv (if exists)

---

## 🔍 Verify Server Status

### Check if Server is Running:

```bash
# WSL terminal मध्ये:
lsof -i:8008
```

### Or:

```bash
netstat -tulpn | grep 8008
```

---

## 🛑 Stop Server Manually

### If Script Doesn't Work:

```bash
# Find process:
lsof -ti:8008

# Kill process:
kill -9 $(lsof -ti:8008)
```

---

## ⚠️ Common Issues

### Issue 1: "Permission denied"
**Solution:**
```bash
chmod +x restart_server.sh
```

### Issue 2: "lsof: command not found"
**Solution:**
```bash
sudo apt-get update
sudo apt-get install lsof
```

### Issue 3: "Port already in use"
**Solution:**
```bash
# Kill process manually:
kill -9 $(lsof -ti:8008)
# Then run script again:
./restart_server.sh
```

---

## 🎯 Network Access from Windows

### WSL Server Access from Windows:

1. **WSL मध्ये Server Start करा:**
   ```bash
   ./restart_server.sh
   ```

2. **Windows Browser मध्ये:**
   ```
   http://localhost:8008
   ```

3. **Other Devices (Same Network):**
   ```
   http://<WSL_IP>:8008
   ```

### Find WSL IP:

```bash
# WSL terminal मध्ये:
hostname -I
```

---

## ✅ Summary

### For WSL Ubuntu:

1. **Make executable (first time):**
   ```bash
   chmod +x restart_server.sh
   ```

2. **Run script:**
   ```bash
   ./restart_server.sh
   ```

3. **Server starts with:**
   - ✅ Network access (`0.0.0.0`)
   - ✅ Hot reload (`--reload`)
   - ✅ Port 8008

---

## 🚀 Quick Start

```bash
# WSL terminal मध्ये:
cd /mnt/d/Project/Katara\ Dental/TDL/Pramit/SubscriptionSaas
chmod +x restart_server.sh
./restart_server.sh
```

---

**WSL मध्ये आता restart script ready आहे!** 🎉

