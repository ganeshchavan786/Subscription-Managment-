# 🚀 How to Run Scripts in PowerShell

## ✅ Correct Ways to Run Scripts

### Method 1: From Project Root (Recommended)

**PowerShell मध्ये:**
```powershell
# Single command with semicolon
cd tools; .\start_podman.bat

# किंवा separate commands
cd tools
.\start_podman.bat
```

**किंवा directly:**
```powershell
.\tools\start_podman.bat
```

### Method 2: Using CMD (Alternative)

**CMD मध्ये:**
```cmd
cd tools
start_podman.bat

किंवा

tools\start_podman.bat
```

---

## ❌ Common Mistakes

### Wrong:
```powershell
cd tools.\start_podman.bat  # ❌ Wrong - no space
cd tools start_podman.bat   # ❌ Wrong - cd doesn't run files
```

### Correct:
```powershell
cd tools; .\start_podman.bat  # ✅ Correct
.\tools\start_podman.bat     # ✅ Correct
```

---

## 📋 Quick Reference

### PowerShell Commands:

```powershell
# Change to tools directory
cd tools

# Run batch script
.\start_podman.bat
.\restart_server.bat
.\check_server_status.bat

# Run multiple scripts (one after another)
.\start_podman.bat; .\check_server_status.bat

# Go back to project root
cd ..
```

### CMD Commands:

```cmd
cd tools
start_podman.bat
restart_server.bat
check_server_status.bat
```

---

## 🔍 Understanding the Syntax

### PowerShell:
- `cd tools` - Change directory
- `.\start_podman.bat` - Run script in current directory
- `;` - Command separator (run multiple commands)

### CMD:
- `cd tools` - Change directory
- `start_podman.bat` - Run script (no `.\` needed)

---

## 💡 Tips

1. **Always use `.\` in PowerShell** when running scripts in current directory
2. **Use semicolon `;`** to run multiple commands in one line
3. **Or use separate lines** for better readability
4. **Scripts automatically change to project root** - no need to worry about paths!

---

## 🎯 Example Workflow

```powershell
# Start Podman containers
cd tools
.\start_podman.bat

# Check server status
.\check_server_status.bat

# Restart server (if needed)
.\restart_server.bat
```

---

**Remember:** Scripts automatically detect project root directory, so you can run them from anywhere! 🚀

