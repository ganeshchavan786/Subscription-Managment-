# 🔄 Hot Reload - Automatic Changes कसे होतात

## 📋 Overview

जेव्हा तुम्ही code मध्ये changes करता, तेव्हा server automatic reload होतो आणि changes लगेच reflect होतात. याला **Hot Reload** किंवा **Auto Reload** म्हणतात.

---

## 🔧 कसे काम करते?

### 1. **Uvicorn `--reload` Flag**

जेव्हा तुम्ही server start करता `--reload` flag सह:

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
```

**काय होते:**
- Uvicorn file system watch करतो (monitoring)
- कोणत्याही `.py` file मध्ये change झाल्यास detect करतो
- Automatic server restart करतो
- Changes लगेच reflect होतात

### 2. **WatchFiles Library**

Uvicorn `watchfiles` library वापरतो:
- Python files (`*.py`) monitor करतो
- Changes detect झाल्यावर server restart करतो
- Fast आणि efficient आहे

---

## 📁 कोणते Files Monitor होतात?

### ✅ Automatic Reload होते:

1. **Python Files** (`*.py`)
   - `app/*.py` - सर्व Python files
   - `app/controllers/*.py`
   - `app/models/*.py`
   - `app/services/*.py`
   - इत्यादी

2. **Configuration Files**
   - `requirements.txt` (जर install केले तर)
   - Environment files

### ⚠️ Manual Reload आवश्यक:

1. **JavaScript Files** (`*.js`)
   - `static/js/*.js`
   - Browser cache clear करावे लागते
   - किंवा Hard Refresh (`Ctrl + Shift + R`)

2. **CSS Files** (`*.css`)
   - `static/css/*.css`
   - Browser cache clear करावे लागते

3. **HTML Templates** (`*.html`)
   - `templates/*.html`
   - Browser refresh करावे लागते

4. **Static Files**
   - Images, fonts, etc.
   - Browser cache clear करावे लागते

---

## 🔍 Server Logs मध्ये काय दिसते?

### File Change Detect झाल्यावर:

```
INFO:     Detected file change in 'app/controllers/auth_controller.py'. Reloading...
INFO:     Stopping reloader process [12345]
INFO:     Stopping server process [12346]
INFO:     Started reloader process [12347]
INFO:     Started server process [12348]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Normal Operation:

```
INFO:     Uvicorn running on http://0.0.0.0:8009 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## ⚡ Quick Examples

### Example 1: Python File Change

```python
# app/controllers/customer_controller.py
# तुम्ही function add केले:

@router.get("/test")
def test_endpoint():
    return {"message": "Test"}
```

**काय होते:**
1. File save करता
2. Uvicorn change detect करतो (2-3 seconds)
3. Server automatic restart होतो
4. New endpoint available होते
5. **No manual restart needed!** ✅

### Example 2: JavaScript File Change

```javascript
// static/js/app.js
// तुम्ही function add केले:

function newFunction() {
    console.log("New function");
}
```

**काय करावे:**
1. File save करा
2. Browser मध्ये Hard Refresh करा: `Ctrl + Shift + R`
3. Changes reflect होतील
4. **Manual browser refresh needed!** ⚠️

---

## 🛠️ Development Workflow

### Recommended Workflow:

1. **Python Changes:**
   ```
   Edit Python file → Save → Wait 2-3 seconds → Test
   ```
   - Automatic reload
   - No action needed

2. **JavaScript/CSS Changes:**
   ```
   Edit JS/CSS file → Save → Hard Refresh (Ctrl+Shift+R) → Test
   ```
   - Manual browser refresh
   - Clear cache if needed

3. **HTML Template Changes:**
   ```
   Edit HTML file → Save → Refresh page → Test
   ```
   - Manual browser refresh

---

## 🔧 Configuration

### Current Setup:

**Local Development (Port 8009):**
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
```

**Podman/Docker:**
- Hot reload **नाही** (containers मध्ये)
- Manual rebuild आवश्यक
- Static files volume mount केलेले असल्यास JS/CSS changes लगेच reflect होतात

---

## 📊 Comparison

| File Type | Auto Reload | Manual Action Needed |
|-----------|-------------|---------------------|
| Python (`.py`) | ✅ Yes | ❌ No |
| JavaScript (`.js`) | ❌ No | ✅ Hard Refresh |
| CSS (`.css`) | ❌ No | ✅ Hard Refresh |
| HTML (`.html`) | ❌ No | ✅ Page Refresh |
| Static Files | ❌ No | ✅ Clear Cache |

---

## 💡 Tips & Best Practices

### 1. **Python Changes:**
- Save करा आणि थोडा वेळ थांबा (2-3 seconds)
- Server logs check करा reload झाला आहे का
- Test करा

### 2. **JavaScript/CSS Changes:**
- Always Hard Refresh: `Ctrl + Shift + R`
- DevTools → Network → "Disable cache" enable करा
- किंवा Incognito mode वापरा

### 3. **Multiple Changes:**
- एकाच वेळी अनेक files edit करू नका
- एक-एक करून test करा
- Errors troubleshoot करणे सोपे होते

### 4. **Production:**
- Production मध्ये `--reload` वापरू नका
- Performance issue होऊ शकते
- Manual restart करा

---

## 🐛 Troubleshooting

### Issue 1: Changes Not Reflecting

**Python Files:**
- Server logs check करा
- File save झाला आहे का verify करा
- Server restart manually करा

**JavaScript/CSS:**
- Hard Refresh करा
- Browser cache clear करा
- DevTools → Network → "Disable cache"

### Issue 2: Server Not Reloading

**Check:**
- `--reload` flag आहे का?
- File save झाला आहे का?
- Server logs check करा

**Solution:**
```bash
# Manual restart
Ctrl + C  # Stop server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8009 --reload
```

### Issue 3: Too Many Reloads

**Problem:**
- File save करताना multiple reloads
- Performance issue

**Solution:**
- File completely edit करा, नंतर save करा
- Auto-save disable करा (temporarily)
- Batch changes करा

---

## 📚 Summary

### ✅ Automatic (Python):
- Python files save → Auto reload → Changes reflect

### ⚠️ Manual (Frontend):
- JS/CSS files save → Hard Refresh → Changes reflect

### 🎯 Best Practice:
- Python changes: Wait for auto reload
- Frontend changes: Always Hard Refresh
- Test after each change

---

## 🔗 Related Documentation

- `docs/LOCAL_DEVELOPMENT_WINDOWS.md` - Local development setup
- `docs/REAL_TIME_CHANGES.md` - Real-time changes guide
- `tools/start_local_dev_port_8009.bat` - Local dev script

---

**💡 Remember:** Hot reload Python files साठी आहे. Frontend files साठी browser refresh आवश्यक आहे!
