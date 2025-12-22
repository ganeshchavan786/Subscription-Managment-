# How to Run Auto-Start Setup

## 🚀 Setup करण्यासाठी Steps

---

## Method 1: Command Prompt (CMD) - Recommended

### Step 1: Command Prompt Open करा (Administrator)

**Option A: Start Menu वरून:**
1. Start Menu open करा
2. "cmd" type करा
3. **"Command Prompt"** वर **Right-click** करा
4. **"Run as administrator"** select करा

**Option B: Run Dialog:**
1. `Win + R` press करा
2. `cmd` type करा
3. `Ctrl + Shift + Enter` press करा (Admin साठी)

### Step 2: Project Directory मध्ये जा

```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### Step 3: Setup Script Run करा

```cmd
setup_autostart.bat
```

**Note:** CMD मध्ये `.\` लागत नाही, direct file name use करा!

### Step 4: Option Select करा

Script run झाल्यावर:
- **Option 1** type करा (Task Scheduler - Recommended)
- Enter press करा

---

## Method 2: PowerShell - Alternative

### Step 1: PowerShell Open करा (Administrator)

**Option A: Start Menu वरून:**
1. Start Menu open करा
2. "powershell" type करा
3. **"Windows PowerShell"** वर **Right-click** करा
4. **"Run as administrator"** select करा

**Option B: Run Dialog:**
1. `Win + X` press करा
2. **"Windows PowerShell (Admin)"** select करा

### Step 2: Project Directory मध्ये जा

```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### Step 3: Setup Script Run करा

```powershell
.\setup_autostart.bat
```

**Note:** PowerShell मध्ये `.\` आवश्यक आहे!

### Step 4: Option Select करा

- **Option 1** type करा (Task Scheduler)
- Enter press करा

---

## Method 3: File Explorer वरून (Easiest)

### Step 1: File Explorer Open करा

1. Project folder open करा:
   ```
   D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas
   ```

### Step 2: Script वर Right-Click करा

1. `setup_autostart.bat` file वर **Right-click** करा
2. **"Run as administrator"** select करा

### Step 3: Option Select करा

- **Option 1** type करा
- Enter press करा

---

## ✅ Quick Commands

### CMD (Command Prompt):
```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
setup_autostart.bat
```

### PowerShell:
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\setup_autostart.bat
```

---

## 🎯 Recommended Method

**File Explorer वरून (Easiest):**
1. File Explorer मध्ये project folder open करा
2. `setup_autostart.bat` वर **Right-click**
3. **"Run as administrator"** select करा
4. Option 1 select करा

---

## ⚠️ Important Notes

1. **Administrator Rights आवश्यक:**
   - Task Scheduler setup साठी admin rights लागतात
   - Right-click → "Run as administrator" करा

2. **CMD vs PowerShell:**
   - **CMD:** `setup_autostart.bat` (no `.\`)
   - **PowerShell:** `.\setup_autostart.bat` (with `.\`)

3. **Option Selection:**
   - **Option 1** = Task Scheduler (Recommended)
   - **Option 2** = Startup Folder (Simple)
   - **Option 3** = Windows Service (Advanced)

---

## 🔍 Verify Setup

Setup complete झाल्यानंतर:

1. **Task Scheduler Check करा:**
   - `Win + R` → `taskschd.msc` → Enter
   - "SubscriptionSaaS" task दिसले पाहिजे

2. **Computer Restart करा:**
   - Server automatically start होईल

3. **Test करा:**
   - Browser: `http://127.0.0.1:8008`
   - Server running आहे का check करा

---

## 📝 Summary

**CMD वरून:**
```cmd
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
setup_autostart.bat
```

**PowerShell वरून:**
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
.\setup_autostart.bat
```

**File Explorer वरून:**
- Right-click → Run as administrator

**All methods work! Choose whichever is easiest for you!** 🚀

