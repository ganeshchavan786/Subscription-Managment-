# Auto-Start Guide - Server Auto-Start on Boot

## 🚀 Computer Start झाल्यावर Server Auto-Start करणे

---

## ✅ Quick Setup (Recommended)

### Option 1: Task Scheduler (Best - Background)

**Setup:**
```bash
# Run as Administrator
.\setup_autostart.bat
# Choose option 1
```

**Advantages:**
- ✅ Background मध्ये run होते
- ✅ User login नंतर देखील run होते
- ✅ System boot वर automatically start होते
- ✅ No window popup

---

### Option 2: Startup Folder (Simple)

**Setup:**
```bash
.\setup_autostart.bat
# Choose option 2
```

**Advantages:**
- ✅ Simple setup
- ✅ User login वर start होते
- ✅ Easy to remove

**Disadvantages:**
- ⚠️ Command window visible
- ⚠️ User login required

---

## 🔧 Manual Setup

### Method 1: Task Scheduler (Recommended)

#### Step 1: Open Task Scheduler
1. Press `Win + R`
2. Type: `taskschd.msc`
3. Press Enter

#### Step 2: Create Task
1. Click **"Create Task"** (right side)
2. **General Tab:**
   - Name: `SubscriptionSaaS`
   - Description: `Auto-start Subscription SaaS Server`
   - Check: **"Run whether user is logged on or not"**
   - Check: **"Run with highest privileges"**

3. **Triggers Tab:**
   - Click **"New"**
   - Begin the task: **"At startup"**
   - Click **"OK"**

4. **Actions Tab:**
   - Click **"New"**
   - Action: **"Start a program"**
   - Program/script: `D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas\start_server_auto.bat`
   - Start in: `D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas`
   - Click **"OK"**

5. **Conditions Tab:**
   - Uncheck: **"Start the task only if the computer is on AC power"**
   - Check: **"Start the task only if the following network connection is available"**
   - Select: **"Any connection"**

6. **Settings Tab:**
   - Check: **"Allow task to be run on demand"**
   - Check: **"Run task as soon as possible after a scheduled start is missed"**
   - If the task fails, restart every: **1 minute**
   - Attempt to restart up to: **3 times**

7. Click **"OK"**
8. Enter admin password if prompted

---

### Method 2: Startup Folder

#### Step 1: Open Startup Folder
1. Press `Win + R`
2. Type: `shell:startup`
3. Press Enter

#### Step 2: Copy Script
1. Copy `start_server_auto.bat` to Startup folder
2. Or create shortcut

**Path:**
```
C:\Users\YourUsername\AppData\Roaming\Microsoft\Windows\Start Menu\Programs\Startup
```

---

## 🛠️ Advanced: Windows Service (Optional)

### Using NSSM (Non-Sucking Service Manager)

#### Step 1: Download NSSM
- Download from: https://nssm.cc/download
- Extract to: `C:\nssm\`

#### Step 2: Install Service
```powershell
# Run PowerShell as Administrator
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

C:\nssm\nssm.exe install SubscriptionSaaS "python.exe" "-m uvicorn app.main:app --host 0.0.0.0 --port 8008"

C:\nssm\nssm.exe set SubscriptionSaaS AppDirectory "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
C:\nssm\nssm.exe set SubscriptionSaaS DisplayName "Subscription SaaS Server"
C:\nssm\nssm.exe set SubscriptionSaaS Description "Auto-start Subscription SaaS Server"
C:\nssm\nssm.exe set SubscriptionSaaS Start SERVICE_AUTO_START

# Start service
C:\nssm\nssm.exe start SubscriptionSaaS
```

#### Step 3: Verify
```powershell
# Check service status
Get-Service SubscriptionSaaS

# Start/Stop service
Start-Service SubscriptionSaaS
Stop-Service SubscriptionSaaS
```

---

## ✅ Verify Auto-Start

### After Setup:

1. **Restart Computer**
2. **Wait 1-2 minutes** (for server to start)
3. **Check if server is running:**
   ```powershell
   netstat -ano | findstr :8008
   # Should show: TCP    0.0.0.0:8008
   ```
4. **Test access:**
   - Local: `http://127.0.0.1:8008`
   - Network: `http://192.168.0.149:8008`
   - ZeroTier: `http://10.121.15.66:8008`

---

## 🗑️ Remove Auto-Start

### Quick Remove:
```bash
.\remove_autostart.bat
```

### Manual Remove:

#### Task Scheduler:
```powershell
# Run as Administrator
schtasks /delete /tn "SubscriptionSaaS" /f
```

#### Startup Folder:
1. Press `Win + R`
2. Type: `shell:startup`
3. Delete `SubscriptionSaaS.bat`

---

## 📊 Comparison

| Method | Pros | Cons |
|--------|------|------|
| **Task Scheduler** | ✅ Background, System boot | ⚠️ Requires admin setup |
| **Startup Folder** | ✅ Simple, Easy | ⚠️ Window visible, Login required |
| **Windows Service** | ✅ Professional, Background | ⚠️ Complex setup, NSSM required |

---

## 🎯 Recommended Setup

**For Most Users:**
✅ **Task Scheduler** - Best balance of features and simplicity

**For Simple Setup:**
✅ **Startup Folder** - Easiest to configure

**For Production:**
✅ **Windows Service** - Most professional

---

## 🔍 Troubleshooting

### Problem: Server not starting automatically

**Solutions:**
1. **Check Task Scheduler:**
   - Open Task Scheduler
   - Find "SubscriptionSaaS" task
   - Check "Last Run Result" - should be "0x0" (success)
   - Check "Last Run Time"

2. **Check Logs:**
   - Task Scheduler → SubscriptionSaaS → History tab
   - Check for errors

3. **Test Script Manually:**
   ```bash
   .\start_server_auto.bat
   # Should start server
   ```

4. **Check Python Path:**
   - Make sure Python is in PATH
   - Or use full path in script

5. **Check Firewall:**
   - Firewall might block on startup
   - Add exception for Python

---

## 📝 Files Created

1. `setup_autostart.bat` - Auto-start setup script
2. `start_server_auto.bat` - Server start script (for auto-start)
3. `remove_autostart.bat` - Remove auto-start script
4. `docs/AUTO_START_GUIDE.md` - This guide

---

## 🎉 Summary

**Auto-Start Setup:**

✅ **Quick:** `.\setup_autostart.bat` → Choose option 1  
✅ **Method:** Task Scheduler (Recommended)  
✅ **Result:** Server auto-starts on computer boot  
✅ **Remove:** `.\remove_autostart.bat`  

**Computer restart झाल्यावर server automatically start होईल!** 🚀

---

**Happy Auto-Starting!** 🎉

