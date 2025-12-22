# ZeroTier VPN Access Guide

## 🌐 ZeroTier Network Setup

### तुमचा Server (ZeroTier IP):
- **ZeroTier IP:** `10.121.15.66`
- **Port:** `8008`
- **Access URL:** `http://10.121.15.66:8008`

---

## ✅ ZeroTier वरून Access करणे

### Advantage:
- ✅ **Different locations** वरून access करू शकतात
- ✅ **Same ZeroTier network** ला connect असले पाहिजे
- ✅ **Internet connection** आवश्यक
- ✅ **Secure VPN** connection

---

## 🚀 Server Setup (तुम्ही)

### Step 1: Server Start करा (ZeroTier साठी)

Server `0.0.0.0` वर start करा - हे सर्व network interfaces वर listen करेल:

```powershell
# PowerShell मध्ये:
.\restart_server.bat

# किंवा manually:
python -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

**Important:** `--host 0.0.0.0` use करा - हे ZeroTier IP वर देखील listen करेल!

---

### Step 2: Verify ZeroTier Connection

```powershell
# ZeroTier IP check करा
ipconfig | findstr "10.121.15.66"

# Should show:
# IPv4 Address . . . . . . . . . . . : 10.121.15.66
```

---

### Step 3: Verify Server Listening

```powershell
# Port 8008 listening आहे का?
netstat -ano | findstr :8008

# Should show:
# TCP    0.0.0.0:8008    0.0.0.0:0    LISTENING
```

**Important:** `0.0.0.0:8008` दिसले पाहिजे - हे सर्व IPs वर listen करेल!

---

## 👥 Team Members साठी Instructions

### Requirements:
1. ✅ **ZeroTier One installed** असावे
2. ✅ **Same ZeroTier network** ला join केले पाहिजे
3. ✅ **ZeroTier connected** असावे (green status)
4. ✅ **Internet connection** आवश्यक

---

## 📱 Team Members कसे Access करतील

### Step 1: ZeroTier Connect करा
- ZeroTier One application open करा
- Network join केले आहे का verify करा
- Status **green** असावा (connected)

### Step 2: Browser मध्ये जा
```
http://10.121.15.66:8008
```

### Step 3: Login करा
- Team members ने त्यांचे credentials use करून login करावे

---

## 🔒 ZeroTier Network Configuration

### Server Machine (तुम्ही):
1. **ZeroTier installed** आहे का?
2. **Network joined** आहे का?
3. **IP assigned** आहे का? (`10.121.15.66`)
4. **Status green** आहे का?

### Team Members:
1. **ZeroTier installed** आहे का?
2. **Same network joined** आहे का?
3. **Status green** आहे का?
4. **IP assigned** आहे का?

---

## 🎯 Access URLs

| Location | URL | Network |
|----------|-----|---------|
| **Local (Same Machine)** | `http://127.0.0.1:8008` | Localhost |
| **Local Network (Wi-Fi)** | `http://192.168.0.149:8008` | Same Wi-Fi |
| **ZeroTier VPN** | `http://10.121.15.66:8008` | ZeroTier Network |

---

## ✅ Testing Checklist

### Server Side (तुम्ही):
- [ ] ZeroTier installed आणि running आहे
- [ ] Network joined आहे
- [ ] IP `10.121.15.66` assigned आहे
- [ ] Server `0.0.0.0:8008` वर running आहे
- [ ] Firewall allow करावा लागेल (ZeroTier port)

### Team Members Side:
- [ ] ZeroTier installed आहे
- [ ] Same network joined आहे
- [ ] Status green (connected) आहे
- [ ] Browser मध्ये `http://10.121.15.66:8008` open केले
- [ ] Login करू शकतात

---

## 🔧 ZeroTier Firewall Setup

### Windows Firewall (Server):
```powershell
# ZeroTier port allow करा (usually 9993)
netsh advfirewall firewall add rule name="ZeroTier" dir=in action=allow protocol=UDP localport=9993

# Application port allow करा
netsh advfirewall firewall add rule name="Subscription SaaS" dir=in action=allow protocol=TCP localport=8008
```

### ZeroTier Network Settings:
1. ZeroTier Central मध्ये जा
2. Network settings check करा
3. **Allow access from** settings verify करा
4. **Route** settings check करा (if needed)

---

## 🆘 Troubleshooting

### Problem: Team members ला ZeroTier वरून access होत नाही

**Solutions:**

1. **Check ZeroTier Status:**
   ```powershell
   # Server वर:
   ipconfig | findstr "10.121.15.66"
   # Should show ZeroTier IP
   ```

2. **Check Server Listening:**
   ```powershell
   netstat -ano | findstr :8008
   # Should show: TCP    0.0.0.0:8008
   ```

3. **Check ZeroTier Connection:**
   - ZeroTier application मध्ये status green आहे का?
   - Network joined आहे का?
   - IP assigned आहे का?

4. **Test from Server:**
   ```powershell
   # Server वरून test करा:
   curl http://10.121.15.66:8008
   # किंवा browser मध्ये: http://10.121.15.66:8008
   ```

5. **Check ZeroTier Network:**
   - ZeroTier Central मध्ये verify करा
   - सर्व members connected आहेत का?
   - Network active आहे का?

---

## 📊 Network Comparison

| Feature | Local Wi-Fi | ZeroTier VPN |
|---------|------------|--------------|
| **Location** | Same physical location | Anywhere (Internet) |
| **Network** | Same Wi-Fi router | ZeroTier network |
| **IP** | `192.168.0.149` | `10.121.15.66` |
| **Setup** | Simple | ZeroTier install required |
| **Security** | Local network | VPN encrypted |
| **Access** | Same building | Global (Internet) |

---

## 🎯 Best Practice

### For Different Locations:
✅ **Use ZeroTier VPN** - `http://10.121.15.66:8008`

### For Same Location:
✅ **Use Local Wi-Fi** - `http://192.168.0.149:8008`

### For Both:
✅ **Server `0.0.0.0` वर start करा** - दोन्ही काम करतील!

---

## 📝 Quick Reference

| Item | Value |
|------|-------|
| **ZeroTier IP** | `10.121.15.66` |
| **Port** | `8008` |
| **URL** | `http://10.121.15.66:8008` |
| **Network** | ZeroTier VPN |
| **Access** | Anywhere (Internet) |

---

## 🎉 Summary

**ZeroTier वरून Access:**

✅ **Server:** `0.0.0.0:8008` वर start करा  
✅ **Team Members:** ZeroTier connected असावे  
✅ **URL:** `http://10.121.15.66:8008`  
✅ **Location:** Anywhere (Internet connection required)  

**Advantage:** Different locations वरून access करू शकतात! 🌍

---

**Happy Remote Collaboration!** 🚀

