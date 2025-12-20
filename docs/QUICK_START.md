# 🚀 Quick Start Guide - Application कसे Run करावे

## Step 1: Python Check करा
```bash
python --version
```
Python 3.8 किंवा त्यापेक्षा जास्त version असावा.

## Step 2: Project Directory मध्ये जा
```bash
cd "D:\Project\Katara Dental\TDL\Pramit\SubscriptionSaas"
```

## Step 3: Virtual Environment Create करा (Optional पण Recommended)
```bash
python -m venv venv
```

## Step 4: Virtual Environment Activate करा
Windows PowerShell मध्ये:
```bash
.\venv\Scripts\Activate.ps1
```

किंवा Command Prompt मध्ये:
```bash
venv\Scripts\activate.bat
```

## Step 5: Dependencies Install करा

### Normal Installation:
```bash
pip install -r requirements.txt
```

### जर SSL Error आला तर:
```bash
pip install --trusted-host pypi.org --trusted-host pypi.python.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### किंवा Individual Packages Install करा:
```bash
pip install fastapi uvicorn[standard] sqlalchemy python-dotenv jinja2 python-multipart pydantic pydantic-settings
```

## Step 6: Application Run करा

### Option 1: Direct Command
```bash
uvicorn app.main:app --reload
```

### Option 2: Batch File वापरा (Windows)
```bash
run.bat
```

## Step 7: Browser मध्ये Open करा
- **Home Page**: http://localhost:8008
- **API Documentation**: http://localhost:8008/docs
- **Customers**: http://localhost:8008/customers
- **Products**: http://localhost:8008/products
- **Subscriptions**: http://localhost:8008/subscriptions
- **Reports**: http://localhost:8008/reports

## ✅ Success!
Application चालू झाल्यावर तुम्हाला terminal मध्ये दिसेल:
```
INFO:     Uvicorn running on http://127.0.0.1:8008
INFO:     Application startup complete.
```

## 🛑 Application Stop करण्यासाठी
Terminal मध्ये `Ctrl + C` दाबा.

---

## Troubleshooting

### Error: "uvicorn command not found"
```bash
pip install uvicorn[standard]
```

### Error: "Module not found"
```bash
pip install -r requirements.txt
```

### Port 8008 already in use
दुसरा port वापरा:
```bash
uvicorn app.main:app --reload --port 8009
```

### Virtual Environment Activate होत नाही
PowerShell मध्ये execution policy set करा:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

