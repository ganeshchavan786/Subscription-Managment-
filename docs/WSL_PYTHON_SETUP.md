# WSL Ubuntu - Python Setup Guide

## 🔧 Python Command Issue in WSL

### Problem:
```
python: command not found
```

### Solution:
WSL Ubuntu मध्ये Python `python3` म्हणून install होते, `python` नाही.

---

## ✅ Quick Fix

### Option 1: Use `python3` Directly

```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

### Option 2: Create Alias (Recommended)

```bash
# Add to ~/.bashrc
echo 'alias python=python3' >> ~/.bashrc
source ~/.bashrc
```

### Option 3: Use Updated Script

Script आता automatically `python3` शोधते:
```bash
./restart_server.sh
```

---

## 🚀 Updated Scripts

### `restart_server.sh` - Auto-detects Python
- ✅ Checks for `python3` first
- ✅ Falls back to `python` if available
- ✅ Shows error if neither found

### `run.sh` - Auto-detects Python
- ✅ Same auto-detection logic

---

## 📋 Verify Python Installation

### Check Python Version:

```bash
# Check python3:
python3 --version

# Check if python exists:
python --version
```

### Expected Output:
```
Python 3.8.10
# or higher version
```

---

## 🔧 Install Python (If Not Installed)

### Ubuntu/Debian:

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

---

## ✅ Virtual Environment Setup

### Create Virtual Environment:

```bash
python3 -m venv venv
```

### Activate Virtual Environment:

```bash
source venv/bin/activate
```

### Install Dependencies:

```bash
pip install -r requirements.txt
```

---

## 🎯 Updated Script Usage

### Now Scripts Auto-Detect Python:

```bash
# Make executable (first time):
chmod +x restart_server.sh

# Run script:
./restart_server.sh
```

**Script automatically:**
- ✅ Finds `python3` or `python`
- ✅ Shows which Python is being used
- ✅ Shows Python version
- ✅ Starts server correctly

---

## 📊 Script Output

### Expected Output:

```
========================================
Restarting Subscription SaaS Server
========================================

Stopping any existing server on port 8008...
No process found on port 8008

Waiting 2 seconds...

Starting server on 0.0.0.0:8008 (Network Access)...

Server will be accessible from:
  - Local: http://127.0.0.1:8008
  - Network: http://172.17.138.71:8008

Using Python: python3
Python version: Python 3.8.10

INFO:     Uvicorn running on http://0.0.0.0:8008 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Application startup complete.
```

---

## ⚠️ Common Issues

### Issue 1: "python: command not found"
**Solution:** Script आता auto-detect करते. जर problem आला तर:
```bash
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8008 --reload
```

### Issue 2: "uvicorn: command not found"
**Solution:**
```bash
pip install uvicorn[standard]
# or
python3 -m pip install uvicorn[standard]
```

### Issue 3: "Module not found: app"
**Solution:** Make sure you're in project directory:
```bash
cd /mnt/d/Project/Katara\ Dental/TDL/Pramit/SubscriptionSaas
```

---

## ✅ Summary

### Scripts Updated:
- ✅ `restart_server.sh` - Auto-detects `python3`
- ✅ `run.sh` - Auto-detects `python3`

### Usage:
```bash
./restart_server.sh
```

**Script automatically finds and uses `python3`!** 🎉

---

**आता script `python3` automatically शोधेल!** ✅

