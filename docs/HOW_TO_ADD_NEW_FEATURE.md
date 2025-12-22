# ➕ नवीन Feature Add करण्यासाठी Step-by-Step Guide

## 📋 Overview

नवीन feature (CRUD, Menu, Report, Page) add करताना, तुम्हाला **manually permissions add करावे लागतील**. UI मध्ये permissions set केले की navbar/menus automatically show/hide होतील.

---

## 🎯 Complete Flow

```
1. नवीन Feature Add करा (Controller, Page, Template)
   ↓
2. Permissions Add करा (UI मध्ये किंवा Database मध्ये)
   ↓
3. Navbar मध्ये has_permission() Use करा
   ↓
4. Test करा - Permissions वरून Menu Show/Hide होईल
```

---

## 📝 Example: "Invoices" Feature Add करा

### **Step 1: Controller Add करा**

```python
# app/controllers/invoice_controller.py
from fastapi import APIRouter, Depends
from app.utils.permissions import require_permission
from app.models.user import User

router = APIRouter(prefix="/api/invoices", tags=["invoices"])

@router.get("/")
def get_invoices(
    current_user: User = Depends(require_permission("invoices", "view"))
):
    # Your code
    return {"invoices": []}
```

### **Step 2: Page Route Add करा**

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

### **Step 3: Permissions Add करा**

#### **Option A: UI मध्ये (Easiest)**

1. Login करा Admin म्हणून
2. Admin → Role and Permissions जा
3. नवीन resource manually add करा:
   - JavaScript मध्ये resources array update करा (temporary)
   - किंवा Database मध्ये direct add करा (see Option B)

#### **Option B: Database मध्ये Direct Add करा**

```python
# scripts/add_invoice_permissions.py
from app.database import SessionLocal
from app.services.permission_service import create_or_update_permission

db = SessionLocal()

# Admin - Full access
create_or_update_permission(db, "admin", "invoices", "view", True)
create_or_update_permission(db, "admin", "invoices", "create", True)
create_or_update_permission(db, "admin", "invoices", "update", True)
create_or_update_permission(db, "admin", "invoices", "delete", True)
create_or_update_permission(db, "admin", "invoices", "import", True)

# Staff - Limited access
create_or_update_permission(db, "staff", "invoices", "view", True)
create_or_update_permission(db, "staff", "invoices", "create", True)
create_or_update_permission(db, "staff", "invoices", "update", True)
create_or_update_permission(db, "staff", "invoices", "delete", False)  # Staff cannot delete
create_or_update_permission(db, "staff", "invoices", "import", True)

# Customer - No access
create_or_update_permission(db, "customer", "invoices", "view", False)
create_or_update_permission(db, "customer", "invoices", "create", False)
create_or_update_permission(db, "customer", "invoices", "update", False)
create_or_update_permission(db, "customer", "invoices", "delete", False)
create_or_update_permission(db, "customer", "invoices", "import", False)

db.commit()
db.close()
print("Invoice permissions added!")
```

#### **Option C: Default Permissions मध्ये Add करा**

```python
# app/services/permission_service.py
def initialize_default_permissions(db: Session):
    default_permissions = [
        # ... existing permissions ...
        
        # Invoice permissions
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
        create_or_update_permission(...)
```

### **Step 4: Permissions UI मध्ये Add करा**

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
    { name: "invoices", actions: ["view", "create", "update", "delete", "import"] }  // NEW
];
```

### **Step 5: Navbar मध्ये Add करा**

```jinja2
{# templates/partials/navbar.html #}
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

### **Step 6: Test करा**

1. Permissions initialize करा:
   ```bash
   python scripts/create_dummy_data.py
   ```

2. Login करा different roles साठी:
   - Admin: Invoices menu दिसेल ✅
   - Staff: Invoices menu दिसेल ✅
   - Customer: Invoices menu दिसणार नाही ❌

3. UI मध्ये permissions change करा:
   - Admin → Role and Permissions
   - Staff साठी `invoices.view` uncheck करा
   - Save करा
   - Staff login करा → Invoices menu hide होईल ❌

---

## 🎨 UI मध्ये Permissions Set करणे

### **Admin → Role and Permissions Page**

1. **Login करा** Admin म्हणून
2. **Navigate करा** Admin → Role and Permissions (किंवा `/permissions`)
3. **Permissions Set करा**:
   - Check/Uncheck checkboxes for each role
   - Example: `invoices.view`
     - Admin: ✅ Check
     - Staff: ✅ Check
     - Customer: ❌ Uncheck
4. **Save करा** button click करा

### **Result:**

- **Admin**: Invoices menu दिसेल + सर्व actions करू शकतो ✅
- **Staff**: Invoices menu दिसेल (जर `view` permission असेल) ✅
- **Customer**: Invoices menu दिसणार नाही (जर `view` permission नसेल) ❌

---

## 🔄 Navbar Automatic Show/Hide

Navbar automatically permissions वरून show/hide होते:

```jinja2
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

**How it works:**
1. User login करतो
2. System user चे permissions load करते
3. `has_permission('invoices', 'view')` check करते
4. जर permission असेल → Menu show होते ✅
5. जर permission नसेल → Menu hide होते ❌

---

## 📊 Permission Structure

### **Resources**
- `customers` - Customer management
- `products` - Product management
- `subscriptions` - Subscription management
- `reports` - Reports
- `admin` - Admin panel
- `users` - User management
- `permissions` - Permission management
- `invoices` - Invoice management (example)

### **Actions**
- `view` - View/Read access
- `create` - Create/Add access
- `update` - Update/Edit access
- `delete` - Delete access
- `import` - Import access
- `export` - Export access
- `manage` - Full management access

### **Roles**
- `admin` - Full access
- `staff` - Limited access
- `customer` - Minimal access

---

## ✅ Summary

### **काय होणार:**
1. ✅ नवीन feature add करा
2. ✅ Permissions manually add करा (UI/DB/Code)
3. ✅ Navbar मध्ये `has_permission()` use करा
4. ✅ UI मध्ये permissions set करा
5. ✅ Navbar automatically show/hide होईल

### **फायदे:**
- 🎯 **User Control**: Admin user permissions set करू शकतो
- 🔄 **Automatic UI**: Navbar permissions वरून automatically update होते
- 🔒 **Flexible**: जे permissions दिले तेच दिसतील
- 📊 **Visual**: UI मध्ये permissions manage करता येतात

---

**Manual Permissions System - User Control, Automatic UI Updates!** 🎉

