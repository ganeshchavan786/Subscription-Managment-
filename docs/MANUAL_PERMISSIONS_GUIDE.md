# 🔧 Manual Permissions System Guide

## 📋 Overview

ही system **Manual Permissions** वापरते. Admin user UI मध्ये permissions set करू शकतो, आणि navbar/menus automatically त्या permissions वरून show/hide होतील.

## 🎯 Flow

```
नवीन Feature Add करा
    ↓
Manual Permissions Add करा (UI मध्ये किंवा Database मध्ये)
    ↓
Admin UI मध्ये Permissions Set करा
    ↓
Navbar/Menus Automatically Show/Hide होतील Permissions वरून
```

## 📝 Step-by-Step: नवीन Feature Add करा

### **Step 1: Feature Add करा (CRUD, Menu, Report, Page)**

Example: "Invoices" feature add करा

#### 1.1 Controller Add करा
```python
# app/controllers/invoice_controller.py
from fastapi import APIRouter, Depends
from app.utils.permissions import require_permission

router = APIRouter(prefix="/api/invoices", tags=["invoices"])

@router.get("/")
def get_invoices(
    current_user: User = Depends(require_permission("invoices", "view"))
):
    # Your code
    pass
```

#### 1.2 Page Route Add करा
```python
# app/main.py
@app.get("/invoices", response_class=HTMLResponse)
async def invoices_page(request: Request):
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check permission
    db = SessionLocal()
    try:
        from app.services.permission_service import check_permission
        has_perm = check_permission(db, user.role, "invoices", "view")
        if not has_perm:
            return RedirectResponse(url="/dashboard", status_code=302)
    finally:
        db.close()
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("invoices.html", context)
```

#### 1.3 Navbar मध्ये Add करा
```jinja2
{# templates/partials/navbar.html #}
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

### **Step 2: Permissions Add करा**

#### Option A: UI मध्ये Add करा (Recommended)

1. Login करा Admin म्हणून
2. Admin → Role and Permissions जा
3. नवीन resource add करा:
   - Resource: `invoices`
   - Actions: `view`, `create`, `update`, `delete`, `import`
   - Roles साठी checkboxes check/uncheck करा
4. Save करा

#### Option B: Database मध्ये Direct Add करा

```python
from app.database import SessionLocal
from app.services.permission_service import create_or_update_permission

db = SessionLocal()

# Admin permissions
create_or_update_permission(db, "admin", "invoices", "view", True)
create_or_update_permission(db, "admin", "invoices", "create", True)
create_or_update_permission(db, "admin", "invoices", "update", True)
create_or_update_permission(db, "admin", "invoices", "delete", True)
create_or_update_permission(db, "admin", "invoices", "import", True)

# Staff permissions
create_or_update_permission(db, "staff", "invoices", "view", True)
create_or_update_permission(db, "staff", "invoices", "create", True)
create_or_update_permission(db, "staff", "invoices", "update", True)
create_or_update_permission(db, "staff", "invoices", "delete", False)  # Staff cannot delete
create_or_update_permission(db, "staff", "invoices", "import", True)

# Customer permissions
create_or_update_permission(db, "customer", "invoices", "view", False)
create_or_update_permission(db, "customer", "invoices", "create", False)
create_or_update_permission(db, "customer", "invoices", "update", False)
create_or_update_permission(db, "customer", "invoices", "delete", False)
create_or_update_permission(db, "customer", "invoices", "import", False)

db.commit()
db.close()
```

#### Option C: Default Permissions मध्ये Add करा

```python
# app/services/permission_service.py
def initialize_default_permissions(db: Session):
    default_permissions = [
        # ... existing permissions ...
        
        # New feature permissions
        {"role": "admin", "resource": "invoices", "action": "view", "allowed": True},
        {"role": "admin", "resource": "invoices", "action": "create", "allowed": True},
        {"role": "admin", "resource": "invoices", "action": "update", "allowed": True},
        {"role": "admin", "resource": "invoices", "action": "delete", "allowed": True},
        {"role": "admin", "resource": "invoices", "action": "import", "allowed": True},
        
        {"role": "staff", "resource": "invoices", "action": "view", "allowed": True},
        {"role": "staff", "resource": "invoices", "action": "create", "allowed": True},
        {"role": "staff", "resource": "invoices", "action": "update", "allowed": True},
        {"role": "staff", "resource": "invoices", "action": "delete", "allowed": False},
        {"role": "staff", "resource": "invoices", "action": "import", "allowed": True},
        
        {"role": "customer", "resource": "invoices", "action": "view", "allowed": False},
        {"role": "customer", "resource": "invoices", "action": "create", "allowed": False},
        {"role": "customer", "resource": "invoices", "action": "update", "allowed": False},
        {"role": "customer", "resource": "invoices", "action": "delete", "allowed": False},
        {"role": "customer", "resource": "invoices", "action": "import", "allowed": False},
    ]
    
    for perm_data in default_permissions:
        create_or_update_permission(
            db=db,
            role=perm_data["role"],
            resource=perm_data["resource"],
            action=perm_data["action"],
            allowed=perm_data["allowed"]
        )
```

### **Step 3: Permissions UI मध्ये Update करा**

`templates/permissions.html` मध्ये resources list update करा:

```javascript
const resources = [
    { name: "customers", actions: ["view", "create", "update", "delete", "import"] },
    { name: "products", actions: ["view", "create", "update", "delete", "import"] },
    { name: "subscriptions", actions: ["view", "create", "update", "delete", "import"] },
    { name: "reports", actions: ["view", "create", "export", "delete"] },
    { name: "admin", actions: ["view", "manage"] },
    { name: "users", actions: ["view", "create", "update", "delete"] },
    { name: "permissions", actions: ["manage"] },
    { name: "invoices", actions: ["view", "create", "update", "delete", "import"] }  // New
];
```

### **Step 4: Test करा**

1. Permissions initialize करा:
   ```bash
   python scripts/create_dummy_data.py
   ```

2. Login करा different roles साठी
3. Check करा navbar मध्ये menu show/hide होत आहे का
4. Check करा pages access होत आहेत का

---

## 🎨 UI मध्ये Permissions Set करणे

### **Admin → Role and Permissions Page**

1. **Login करा** Admin म्हणून
2. **Navigate करा** Admin → Role and Permissions
3. **Permissions Set करा**:
   - Check/Uncheck checkboxes for each role
   - Resource: `invoices`
   - Actions: `view`, `create`, `update`, `delete`, `import`
   - Admin: सर्व check ✅
   - Staff: `view`, `create`, `update`, `import` check ✅ (delete नाही)
   - Customer: सर्व uncheck ❌
4. **Save करा** button click करा

### **Result:**

- **Admin**: Invoices menu दिसेल + सर्व actions करू शकतो ✅
- **Staff**: Invoices menu दिसेल + view/create/update/import करू शकतो (delete नाही) ✅
- **Customer**: Invoices menu दिसणार नाही ❌

---

## 🔄 Navbar Automatic Show/Hide

Navbar automatically permissions वरून show/hide होते:

```jinja2
{# templates/partials/navbar.html #}
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

**How it works:**
1. User login करतो
2. System user चे permissions load करते
3. `has_permission('invoices', 'view')` check करते
4. जर permission असेल → Menu show होते
5. जर permission नसेल → Menu hide होते

---

## 📊 Permission Structure

### **Resources (Resources)**
- `customers` - Customer management
- `products` - Product management
- `subscriptions` - Subscription management
- `reports` - Reports
- `admin` - Admin panel
- `users` - User management
- `permissions` - Permission management
- `invoices` - Invoice management (example)

### **Actions (Actions)**
- `view` - View/Read access
- `create` - Create/Add access
- `update` - Update/Edit access
- `delete` - Delete access
- `import` - Import access
- `export` - Export access
- `manage` - Full management access

### **Roles (Roles)**
- `admin` - Full access
- `staff` - Limited access
- `customer` - Minimal access

---

## ✅ Best Practices

1. **नवीन Feature Add केले की:**
   - Permissions manually add करा
   - UI मध्ये test करा
   - Navbar मध्ये `has_permission()` use करा

2. **Permissions Set करताना:**
   - Principle of least privilege: जेवढे कमी permissions द्या
   - Test करा different roles साठी
   - Document करा custom permissions

3. **UI मध्ये:**
   - Always use `has_permission()` for menu visibility
   - Check permissions before showing buttons
   - Show appropriate error messages

---

## 🚀 Quick Reference

### **Add New Feature:**
1. Controller/Page add करा
2. Permissions add करा (UI/DB/Code)
3. Navbar मध्ये `has_permission()` use करा
4. Test करा

### **Set Permissions via UI:**
1. Admin → Role and Permissions
2. Check/Uncheck boxes
3. Save करा
4. Navbar automatically update होईल

### **Check Permissions:**
```python
# Backend
from app.services.permission_service import check_permission
has_perm = check_permission(db, user.role, "invoices", "view")

# Frontend (Template)
{% if has_permission('invoices', 'view') %}
    <!-- Show content -->
{% endif %}
```

---

**Manual Permissions System - User Control, Automatic UI Updates!** 🎉

