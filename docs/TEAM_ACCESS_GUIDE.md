# Team Access Guide - LAN Network Access

## ✅ होय! Team Members LAN वरून access करू शकतात

---

## 🌐 Network Setup

### Server Machine (तुमचा Computer):
- **IP Address:** `192.168.0.149` (Wi-Fi)
- **Port:** `8008`
- **Access URL:** `http://192.168.0.149:8008`

---

## 🚀 Server Start करणे (तुम्ही)

### Step 1: Server Start करा
```powershell
# PowerShell मध्ये:
.\restart_server.bat

# किंवा manually:
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

### Step 2: Verify करा
Terminal मध्ये हे दिसले पाहिजे:
```
INFO:     Uvicorn running on http://0.0.0.0:8008
```

**Important:** `0.0.0.0:8008` दिसले पाहिजे, `127.0.0.1:8008` नाही!

---

## 👥 Team Members साठी Instructions

### Requirements:
1. ✅ Same Wi-Fi network ला connect असले पाहिजे
2. ✅ Server running असले पाहिजे (तुमच्या computer वर)
3. ✅ Firewall allow करावा लागेल

---

## 📱 Team Members कसे Access करतील

### Step 1: Same Wi-Fi ला Connect करा
- Team members ने तुमच्या computer च्या same Wi-Fi network ला connect करावे

### Step 2: Browser मध्ये जा
```
http://192.168.0.149:8008
```

### Step 3: Login करा
- Team members ने त्यांचे credentials use करून login करावे

---

## 🔒 Security & Access

### Current Setup:
- ✅ Same network वरून access
- ✅ Authentication required (login)
- ✅ Role-based permissions (Admin, Staff, Customer)

### Important Notes:
- ⚠️ Server running असले पाहिजे (तुमचा computer on असावा)
- ⚠️ Same Wi-Fi network आवश्यक
- ⚠️ Firewall allow करावा लागेल

---

## 🔧 Firewall Setup (तुम्ही)

### Windows Firewall:
```powershell
# Run as Administrator
netsh advfirewall firewall add rule name="Subscription SaaS" dir=in action=allow protocol=TCP localport=8008
```

### Verify Firewall:
```powershell
# Check if rule exists
netsh advfirewall firewall show rule name="Subscription SaaS"
```

---

## 📊 Network Status Check

### Server Machine वर Check करा:
```powershell
# Port listening आहे का?
netstat -ano | findstr :8008

# Should show:
# TCP    0.0.0.0:8008    0.0.0.0:0    LISTENING
```

### Team Members वरून Test करा:
```bash
# Ping test
ping 192.168.0.149

# Port test (if telnet available)
telnet 192.168.0.149 8008
```

---

## 🌐 ZeroTier VPN Access (Different Locations)

### For Team Members from Different Locations:

**ZeroTier VPN वरून Access:**
- **URL:** `http://10.121.15.66:8008`
- **Requirements:**
  - ZeroTier One installed
  - Same ZeroTier network joined
  - ZeroTier connected (green status)
  - Internet connection

**See:** `docs/ZEROTIER_ACCESS_GUIDE.md` for complete guide

---

## 🎯 Quick Reference

| Item | Value | Network |
|------|-------|---------|
| **Local Wi-Fi IP** | `192.168.0.149` | Same Wi-Fi |
| **ZeroTier IP** | `10.121.15.66` | ZeroTier VPN |
| **Port** | `8008` | Both |
| **Local URL** | `http://192.168.0.149:8008` | Same Wi-Fi |
| **VPN URL** | `http://10.121.15.66:8008` | ZeroTier VPN |
| **Access** | Browser मध्ये URL enter करा | Both |

---

## ✅ Testing Checklist

### Server Side (तुम्ही):
- [ ] Server running आहे (`0.0.0.0:8008`)
- [ ] Firewall rule added आहे
- [ ] Port 8008 listening आहे
- [ ] Local access working आहे (`http://127.0.0.1:8008`)

### Team Members Side:
- [ ] Same Wi-Fi network ला connect आहे
- [ ] Browser मध्ये `http://192.168.0.149:8008` open केले
- [ ] Login page दिसत आहे
- [ ] Login करू शकतात

---

## 🆘 Troubleshooting

### Problem: Team members ला access होत नाही

**Solutions:**
1. **Check Server:**
   ```powershell
   netstat -ano | findstr :8008
   # Should show 0.0.0.0:8008, NOT 127.0.0.1:8008
   ```

2. **Check Firewall:**
   ```powershell
   netsh advfirewall firewall show rule name="Subscription SaaS"
   ```

3. **Check Network:**
   - Same Wi-Fi network आहे का?
   - IP address correct आहे का? (`ipconfig` run करा)

4. **Test Locally First:**
   - तुम्ही `http://192.168.0.149:8008` वरून access करू शकता का?
   - जर हो, तर team members ला देखील होईल

---

## 📝 Team Members साठी Quick Guide

### Step 1: Wi-Fi Connect करा
- Server च्या same Wi-Fi network ला connect करा

### Step 2: Browser Open करा
- Chrome, Firefox, Edge - कोणताही browser

### Step 3: URL Enter करा
```
http://192.168.0.149:8008
```

### Step 4: Login करा
- तुमचे credentials use करून login करा

---

## 🎉 Summary

**होय! Team members LAN वरून access करू शकतात:**

✅ Same Wi-Fi network → Access possible  
✅ Server running → Access possible  
✅ Firewall configured → Access possible  
✅ Browser मध्ये URL → Access possible  

**URL:** `http://192.168.0.149:8008`

---

**Happy Collaboration!** 🚀

