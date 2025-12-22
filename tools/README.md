# 🛠️ Tools & Scripts Directory

या folder मध्ये सर्व batch scripts, PowerShell scripts, shell scripts आणि related documentation files आहेत.

## 📁 File Categories

### 🪟 Windows Batch Scripts (.bat)
- **Server Management:**
  - `run.bat` - Basic server start
  - `run_local.bat` - Localhost only
  - `run_network.bat` - Network access
  - `restart_server.bat` - Restart server
  - `check_server_status.bat` - Check if server is running
  - `start_server_auto.bat` - Auto-start server script
  - `start_server_zerotier.bat` - Start with ZeroTier network

- **Local Development:**
  - `setup_local_dev.bat` - Setup local development environment
  - `start_local_dev.bat` - Start local development server (port 8008, with hot-reload)
  - `start_local_dev_port_8009.bat` - Start local dev on port 8009 (to run alongside Podman)
  - `start_local_dev_worker.bat` - Start background worker for local dev

- **Docker/Podman:**
  - `check_docker.bat` - Check Docker installation
  - `start_docker.bat` - Start Docker containers
  - `stop_docker.bat` - Stop Docker containers
  - `docker_logs.bat` - View Docker logs
  - `update_docker.bat` - Update Docker containers (rebuild & restart)
  - `quick_update_docker.bat` - Quick update (one command)
  - `check_podman.bat` - Check Podman installation
  - `start_podman.bat` - Start Podman containers
  - `stop_podman.bat` - Stop Podman containers
  - `podman_logs.bat` - View Podman logs
  - `update_podman.bat` - Update Podman containers (rebuild & restart)
  - `quick_update_podman.bat` - Quick update (one command)

- **Auto-Start:**
  - `setup_autostart.bat` - Setup auto-start on Windows boot
  - `remove_autostart.bat` - Remove auto-start configuration
  - `RUN_AUTOSTART.bat` - Quick launcher for setup

- **Workers:**
  - `start_worker.bat` - Start background worker

### 🔷 PowerShell Scripts (.ps1)
- `start_server_network.ps1` - PowerShell script for network access

### 🐧 Shell Scripts (.sh)
- `run.sh` - Linux/WSL server start
- `restart_server.sh` - Linux/WSL server restart

### 📚 Documentation Files (.md)
- `PODMAN_WINDOWS_SETUP.md` - Podman setup guide
- `DOCKER_WINDOWS_SETUP.md` - Docker setup guide
- `DOCKER_QUICK_START.md` - Docker quick start
- `INSTALL_DOCKER.md` - Docker installation guide
- `HOW_TO_RUN_AUTOSTART.md` - Auto-start guide
- `HOW_TO_RUN_SCRIPTS.md` - How to run scripts in PowerShell
- `QUICK_AUTO_START.md` - Quick auto-start reference
- `QUICK_SETUP_STEPS.md` - Quick setup steps
- `QUICK_START.md` - Quick start guide
- `VERIFY_AUTOSTART.md` - Auto-start verification
- `WSL_QUICK_START.md` - WSL quick start guide

## 🚀 Quick Usage

### Windows (Batch Scripts)
```cmd
cd tools
.\start_podman.bat
.\check_server_status.bat
.\restart_server.bat
.\update_podman.bat          # Update containers after code changes
.\quick_update_podman.bat    # Quick update (one command)
```

**किंवा project root मधून:**
```cmd
.\tools\start_podman.bat
.\tools\check_server_status.bat
.\tools\restart_server.bat
.\tools\update_podman.bat     # Update containers after code changes
```

### PowerShell
```powershell
cd tools
.\start_server_network.ps1
```

### Linux/WSL (Shell Scripts)
```bash
cd tools
./run.sh
./restart_server.sh
```

## 📝 Important Notes

- ✅ **सर्व scripts automatically project root directory detect करतात**
- ✅ Scripts `tools` folder मधून run करता येतात
- ✅ Scripts project root directory मधून देखील run करता येतात
- ✅ सर्व scripts project root directory मध्ये change करतात before running commands

## 🔧 Script Path Handling

सर्व scripts automatically project root directory detect करतात:

**Batch Scripts:**
```batch
REM Change to project root directory (parent of tools folder)
cd /d "%~dp0.."
```

**Shell Scripts:**
```bash
# Change to project root directory (parent of tools folder)
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR/.."
```

**PowerShell Scripts:**
```powershell
# Change to project root directory (parent of tools folder)
$scriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $scriptPath "..")
```

---

**Created:** Tools directory for better organization  
**Last Updated:** 2025-12-22
