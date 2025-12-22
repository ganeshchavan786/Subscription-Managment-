# Network Access Guide - IP Configuration

## 🌐 Your Network IP Addresses

From your `ipconfig` output:

| Adapter | IP Address | Use Case |
|---------|-----------|----------|
| **Wi-Fi** | `192.168.0.149` | ✅ **Best for local network access** |
| ZeroTier One | `10.121.15.66` | VPN network (if using ZeroTier) |
| Local Area Connection* 12 | `192.168.137.1` | Hotspot/Virtual adapter |

---

## 🚀 How to Run Project

### Option 1: Network Access (Recommended) 🌐

**Access from:**
- Same machine: `http://127.0.0.1:8008` or `http://localhost:8008`
- Other devices on same network: `http://192.168.0.149:8008`
- Mobile phones on same Wi-Fi: `http://192.168.0.149:8008`

**Run:**
```bash
run_network.bat
```

**Or manually:**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

---

### Option 2: Localhost Only 🏠

**Access from:**
- Same machine only: `http://127.0.0.1:8008` or `http://localhost:8008`

**Run:**
```bash
run_local.bat
```

**Or manually:**
```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8008 --reload
```

---

## 📱 Access from Mobile/Other Devices

### Step 1: Start Server
```bash
run_network.bat
```

### Step 2: Find Your IP
- Your Wi-Fi IP: `192.168.0.149`
- Or check with: `ipconfig` → Look for "Wireless LAN adapter Wi-Fi"

### Step 3: Access from Mobile
1. Connect mobile to **same Wi-Fi network**
2. Open browser on mobile
3. Go to: `http://192.168.0.149:8008`

---

## 🔒 Firewall Settings

If you can't access from other devices:

### Windows Firewall:
1. Open **Windows Defender Firewall**
2. Click **Allow an app or feature**
3. Find **Python** or add new rule
4. Allow **Port 8008** for **Inbound connections**

### Quick Command (Run as Admin):
```powershell
netsh advfirewall firewall add rule name="Subscription SaaS" dir=in action=allow protocol=TCP localport=8008
```

---

## 🌍 Access from Internet (Advanced)

### Using ZeroTier VPN:
If you have ZeroTier setup:
- IP: `10.121.15.66:8008`
- Access from any device connected to same ZeroTier network

### Using Port Forwarding:
1. Configure router port forwarding (Port 8008)
2. Use your public IP (check: `whatismyip.com`)
3. **⚠️ Security Warning:** Only do this if you have proper security (HTTPS, authentication)

---

## ✅ Quick Test

### Test Local Access:
```bash
# Start server
run_network.bat

# In browser (same machine)
http://127.0.0.1:8008
http://localhost:8008
```

### Test Network Access:
```bash
# Start server
run_network.bat

# From another device on same network
http://192.168.0.149:8008
```

---

## 🎯 Recommended Setup

**For Development:**
- Use `run_network.bat` (0.0.0.0)
- Access from: `http://192.168.0.149:8008`
- Test on mobile devices on same Wi-Fi

**For Production:**
- Use proper web server (Nginx, Apache)
- Configure HTTPS
- Use domain name
- Set up proper security

---

## 📝 Summary

| Scenario | Use IP | Command |
|----------|--------|---------|
| **Local only** | `127.0.0.1` | `run_local.bat` |
| **Network access** | `0.0.0.0` | `run_network.bat` |
| **Mobile/Other devices** | `192.168.0.149` | `run_network.bat` |

---

**Your Main IP:** `192.168.0.149` (Wi-Fi)  
**Best Command:** `run_network.bat` (for network access)

---

**Happy Coding!** 🚀

