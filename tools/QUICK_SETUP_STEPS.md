# Quick Setup Steps - Auto-Start

## 🚀 Current Situation

Script run झाला आहे आणि option select करण्यासाठी wait करत आहे.

---

## ⚠️ Important: Administrator Rights Required

**Task Scheduler setup साठी Administrator rights आवश्यक आहेत!**

---

## ✅ Solution: Script Stop करा आणि Admin म्हणून Run करा

### Step 1: Current Script Stop करा
- Terminal मध्ये `Ctrl + C` press करा
- Script stop होईल

### Step 2: PowerShell Admin म्हणून Open करा

**Method 1: Start Menu**
1. Start Menu open करा
2. "powershell" type करा
3. **"Windows PowerShell"** वर **Right-click** करा
4. **"Run as administrator"** select करा

**Method 2: Run Dialog**
1. `Win + X` press करा
2. **"Windows PowerShell (Admin)"** select करा

### Step 3: Project Directory मध्ये जा

```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### Step 4: Setup Script Run करा

```powershell
.\setup_autostart.bat
```

### Step 5: Option Select करा

Script run झाल्यावर:
- **`1`** type करा (Task Scheduler - Recommended)
- **Enter** press करा

---

## 🎯 Alternative: File Explorer Method (Easiest)

### Step 1: File Explorer Open करा
- Project folder open करा:
  ```
  D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas
  ```

### Step 2: Script वर Right-Click
- `setup_autostart.bat` file वर **Right-click** करा
- **"Run as administrator"** select करा

### Step 3: Option Select
- **`1`** type करा
- **Enter** press करा

---

## 📝 Quick Commands

**Current Terminal मध्ये:**
1. `Ctrl + C` press करा (script stop करण्यासाठी)
2. PowerShell Admin open करा
3. Run:
   ```powershell
   cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
   .\setup_autostart.bat
   ```
4. `1` type करा आणि Enter press करा

---

## ✅ After Setup

Setup complete झाल्यानंतर:
- ✅ Task Scheduler मध्ये task create होईल
- ✅ Computer restart झाल्यावर server automatically start होईल
- ✅ Background मध्ये run होईल (no window)

---

**Right now: `Ctrl + C` press करा, नंतर Admin PowerShell मध्ये script run करा!** 🚀

