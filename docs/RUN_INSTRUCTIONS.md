# 🚀 Application Run करण्यासाठी Instructions

## 📋 Step-by-Step Guide

### 1️⃣ Terminal/Command Prompt Open करा
- Windows Key + R दाबा
- `powershell` टाइप करा आणि Enter दाबा
- किंवा `cmd` टाइप करा

### 2️⃣ Project Directory मध्ये जा
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### 3️⃣ Dependencies Install करा

**Option A: Normal Installation**
```powershell
pip install -r requirements.txt
```

**Option B: जर SSL Error आला तर**
```powershell
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

**Option C: Individual Packages**
```powershell
pip install fastapi
pip install "uvicorn[standard]"
pip install sqlalchemy
pip install python-dotenv
pip install jinja2
pip install python-multipart
pip install pydantic
pip install pydantic-settings
```

### 4️⃣ Application Run करा

**Method 1: Direct Command**
```powershell
uvicorn app.main:app --reload
```

**Method 2: Batch File वापरा**
```powershell
.\run.bat
```

**Method 3: Custom Port साठी**
```powershell
uvicorn app.main:app --reload --port 8008
```

### 5️⃣ Browser मध्ये Open करा

Application चालू झाल्यावर browser मध्ये खालील URLs open करा:

- 🏠 **Home Page**: http://localhost:8008
- 📚 **API Documentation**: http://localhost:8008/docs
- 👥 **Customers**: http://localhost:8008/customers
- 📦 **Products**: http://localhost:8008/products
- 🔄 **Subscriptions**: http://localhost:8008/subscriptions
- 📊 **Reports**: http://localhost:8008/reports

---

## ✅ Success Indicators

Terminal मध्ये तुम्हाला दिसेल:
```
INFO:     Uvicorn running on http://127.0.0.1:8008 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## 🛑 Application Stop करण्यासाठी

Terminal मध्ये:
```
Ctrl + C
```

---

## 🔧 Common Issues & Solutions

### Issue 1: "uvicorn command not found"
**Solution:**
```powershell
pip install uvicorn[standard]
```

### Issue 2: "Module not found: app"
**Solution:**
Make sure तुम्ही project directory मध्ये आहात:
```powershell
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

### Issue 3: Port 8008 already in use
**Solution:**
दुसरा port वापरा:
```powershell
uvicorn app.main:app --reload --port 8009
```

### Issue 4: SSL Certificate Error
**Solution:**
```powershell
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org fastapi uvicorn[standard] sqlalchemy python-dotenv jinja2 python-multipart pydantic pydantic-settings
```

### Issue 5: Database Error
**Solution:**
Database automatically create होईल. जर problem आला तर:
```powershell
# Delete existing database file
del subscription_saas.db

# Application पुन्हा run करा
uvicorn app.main:app --reload
```

---

## 📝 Quick Commands Summary

```powershell
# Navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# Install dependencies
pip install -r requirements.txt

# Run application
uvicorn app.main:app --reload

# Open in browser
start http://localhost:8008
```

---

## 🎯 First Time Setup (Complete)

```powershell
# 1. Navigate to project
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"

# 2. Install all packages
pip install fastapi "uvicorn[standard]" sqlalchemy python-dotenv jinja2 python-multipart pydantic pydantic-settings

# 3. Run application
uvicorn app.main:app --reload

# 4. Open browser
start http://localhost:8008
```

---

**Note**: Application चालू झाल्यावर database automatically create होईल (`subscription_saas.db` file).

