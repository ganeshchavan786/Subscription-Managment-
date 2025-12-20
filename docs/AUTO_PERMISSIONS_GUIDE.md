# Automatic Role & Permission Management Guide

## 📋 Overview

जेव्हा नवीन menu किंवा features add करतात, तेव्हा ते automatically role आणि permission management मध्ये integrate होण्यासाठी हा guide आहे.

---

## 🎯 How It Works

### **Current System:**
1. **Resources** - Customers, Products, Subscriptions, Reports, Admin, Users, Permissions
2. **Actions** - view, create, update, delete, import, export, manage
3. **Roles** - admin, staff, customer (आणि custom roles)

### **Automatic Integration Process:**

#### **Step 1: Add Resource to Permissions System**

**File:** `static/js/admin.js`

```javascript
// resources array मध्ये नवीन resource add करा
const resources = [
    { name: "customers", actions: ["view", "create", "update", "delete", "import"] },
    { name: "products", actions: ["view", "create", "update", "delete", "import"] },
    { name: "subscriptions", actions: ["view", "create", "update", "delete", "import"] },
    { name: "reports", actions: ["view", "create", "export", "delete"] },
    { name: "admin", actions: ["view", "manage"] },
    { name: "users", actions: ["view", "create", "update", "delete"] },
    { name: "permissions", actions: ["manage"] },
    // नवीन resource add करा:
    { name: "your_new_feature", actions: ["view", "create", "update", "delete"] }
];
```

#### **Step 2: Initialize Default Permissions**

**File:** `app/services/permission_service.py`

```python
def initialize_default_permissions(db: Session):
    default_permissions = [
        # ... existing permissions ...
        
        # नवीन resource साठी default permissions add करा:
        {"role": "admin", "resource": "your_new_feature", "action": "view", "allowed": True},
        {"role": "admin", "resource": "your_new_feature", "action": "create", "allowed": True},
        {"role": "admin", "resource": "your_new_feature", "action": "update", "allowed": True},
        {"role": "admin", "resource": "your_new_feature", "action": "delete", "allowed": True},
        
        {"role": "staff", "resource": "your_new_feature", "action": "view", "allowed": True},
        {"role": "staff", "resource": "your_new_feature", "action": "create", "allowed": True},
        {"role": "staff", "resource": "your_new_feature", "action": "update", "allowed": True},
        {"role": "staff", "resource": "your_new_feature", "action": "delete", "allowed": False},
        
        {"role": "customer", "resource": "your_new_feature", "action": "view", "allowed": False},
        # ... etc
    ]
```

#### **Step 3: Add Permission Checks in Controllers**

**File:** `app/controllers/your_controller.py`

```python
from app.utils.permissions import require_admin_or_staff, check_permission
from app.services.permission_service import check_permission as dynamic_check_permission

@router.get("/your-feature/")
def get_your_feature(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get your feature - Check permission"""
    # Dynamic permission check
    if not dynamic_check_permission(db, current_user.role, "your_new_feature", "view"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Your code here
    pass

@router.post("/your-feature/")
def create_your_feature(
    feature: YourFeatureCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin_or_staff)
):
    """Create your feature - Check permission"""
    # Dynamic permission check
    if not dynamic_check_permission(db, current_user.role, "your_new_feature", "create"):
        raise HTTPException(status_code=403, detail="Permission denied")
    
    # Your code here
    pass
```

#### **Step 4: Add Permission Checks in Frontend**

**File:** `templates/your_feature.html`

```html
{% if user_role == 'admin' or user_role == 'staff' %}
    <button onclick="createFeature()">Create</button>
{% endif %}
```

**File:** `static/js/your_feature.js`

```javascript
// Permission check before API call
async function createFeature() {
    // Check permission (if you have user role info)
    if (window.userRole !== 'admin' && window.userRole !== 'staff') {
        showAlert('You do not have permission to create', 'error');
        return;
    }
    
    // Your API call
}
```

#### **Step 5: Add Navigation Menu (Optional)**

**File:** `templates/partials/navbar.html`

```html
{% if user_role == 'admin' or user_role == 'staff' %}
    <a href="/your-feature">Your Feature</a>
{% endif %}
```

---

## 🔄 Automatic Process Flow

### **When Adding New Feature:**

1. **Define Resource** → `resources` array मध्ये add करा
2. **Set Default Permissions** → `initialize_default_permissions()` मध्ये add करा
3. **Add Permission Checks** → Controllers मध्ये `check_permission()` use करा
4. **Update UI** → Frontend मध्ये role checks add करा
5. **Test** → Admin panel मध्ये permissions configure करा

### **Admin Can Then:**
- Admin panel → "Role and Permissions" tab
- Select role (e.g., "staff")
- Find "Your New Feature" resource
- Enable/disable actions (view, create, update, delete)
- Save permissions

---

## 📝 Example: Adding "Invoices" Feature

### **1. Add to Resources Array**

```javascript
// static/js/admin.js
const resources = [
    // ... existing ...
    { name: "invoices", actions: ["view", "create", "update", "delete", "export", "print"] }
];
```

### **2. Add Default Permissions**

```python
# app/services/permission_service.py
default_permissions = [
    # Admin - Full access
    {"role": "admin", "resource": "invoices", "action": "view", "allowed": True},
    {"role": "admin", "resource": "invoices", "action": "create", "allowed": True},
    {"role": "admin", "resource": "invoices", "action": "update", "allowed": True},
    {"role": "admin", "resource": "invoices", "action": "delete", "allowed": True},
    {"role": "admin", "resource": "invoices", "action": "export", "allowed": True},
    {"role": "admin", "resource": "invoices", "action": "print", "allowed": True},
    
    # Staff - Limited access
    {"role": "staff", "resource": "invoices", "action": "view", "allowed": True},
    {"role": "staff", "resource": "invoices", "action": "create", "allowed": True},
    {"role": "staff", "resource": "invoices", "action": "update", "allowed": True},
    {"role": "staff", "resource": "invoices", "action": "delete", "allowed": False},
    {"role": "staff", "resource": "invoices", "action": "export", "allowed": True},
    {"role": "staff", "resource": "invoices", "action": "print", "allowed": True},
    
    # Customer - View only
    {"role": "customer", "resource": "invoices", "action": "view", "allowed": True},
    {"role": "customer", "resource": "invoices", "action": "create", "allowed": False},
    {"role": "customer", "resource": "invoices", "action": "update", "allowed": False},
    {"role": "customer", "resource": "invoices", "action": "delete", "allowed": False},
    {"role": "customer", "resource": "invoices", "action": "export", "allowed": True},
    {"role": "customer", "resource": "invoices", "action": "print", "allowed": True},
]
```

### **3. Add Permission Checks**

```python
# app/controllers/invoice_controller.py
from app.services.permission_service import check_permission

@router.get("/invoices/")
def get_invoices(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not check_permission(db, current_user.role, "invoices", "view"):
        raise HTTPException(status_code=403, detail="Permission denied")
    # ... rest of code
```

### **4. Update UI**

```html
<!-- templates/invoices.html -->
{% if user_role == 'admin' or user_role == 'staff' %}
    <button onclick="createInvoice()">Create Invoice</button>
{% endif %}
```

---

## 🎨 UI Integration

### **Permissions Tab Automatically Shows:**
- ✅ नवीन resource automatically दिसेल
- ✅ सर्व actions checkboxes automatically दिसतील
- ✅ "Select All" checkbox automatically काम करेल
- ✅ Admin role permissions automatically save होतील

### **No Manual UI Changes Needed:**
- Permissions tab dynamically loads resources from `resources` array
- UI automatically adapts to new resources
- Admin can configure permissions via UI

---

## 🔧 Helper Functions

### **Check Permission in Backend:**

```python
from app.services.permission_service import check_permission

# In your controller
if not check_permission(db, current_user.role, "resource_name", "action_name"):
    raise HTTPException(status_code=403, detail="Permission denied")
```

### **Check Permission in Frontend:**

```javascript
// Check if user has permission (if role info available)
if (window.userRole === 'admin' || window.userRole === 'staff') {
    // Allow action
} else {
    showAlert('Permission denied', 'error');
}
```

---

## ✅ Checklist for New Feature

- [ ] Add resource to `resources` array in `admin.js`
- [ ] Add default permissions in `permission_service.py`
- [ ] Add permission checks in controller
- [ ] Add role checks in frontend UI
- [ ] Add navigation link (if needed)
- [ ] Test permissions in Admin panel
- [ ] Verify all roles can/cannot access as expected

---

## 🚀 Quick Start Template

```python
# 1. Add to resources array
{ name: "new_feature", actions: ["view", "create", "update", "delete"] }

# 2. Add default permissions
{"role": "admin", "resource": "new_feature", "action": "view", "allowed": True},
{"role": "staff", "resource": "new_feature", "action": "view", "allowed": True},
{"role": "customer", "resource": "new_feature", "action": "view", "allowed": False},

# 3. Add permission check
if not check_permission(db, current_user.role, "new_feature", "view"):
    raise HTTPException(status_code=403, detail="Permission denied")
```

---

## 📌 Important Notes

1. **Resource Name** - Always use lowercase, no spaces (e.g., "your_feature")
2. **Action Names** - Standard actions: view, create, update, delete, import, export, manage
3. **Default Permissions** - Always set for admin, staff, customer roles
4. **Permission Checks** - Always check before allowing action
5. **UI Checks** - Hide/show buttons based on role

---

**सारांश:** नवीन feature add करताना फक्त 3-4 files मध्ये changes करावे लागतात, आणि permissions automatically UI मध्ये दिसतील! 🎉

