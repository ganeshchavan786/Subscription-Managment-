# 📊 Report Management System Guide

## 🎯 Overview

Admin user UI मध्ये reports manage करू शकतो - कोणता report कोणाला दाखवायचा ते select करू शकतो. Navbar automatically त्या assignments वरून reports show करते.

## 🔄 Flow

```
1. Admin → Reports Management Tab जा
2. सर्व Reports दिसतील
3. प्रत्येक Report साठी Roles Select करा (Admin, Staff, Customer)
4. Save करा
5. Navbar Automatically Update होईल
```

## 📝 How It Works

### **Step 1: Initialize Reports**

पहिल्यांदा default reports initialize करा:

1. Admin → Reports Management Tab जा
2. "Initialize Default Reports" button click करा
3. Default reports automatically add होतील:
   - General Reports
   - Advanced Reports
   - Expiry Report
   - Financial Reports
   - Retention Reports
   - Billing Reports
   - Growth Reports

### **Step 2: Assign Reports to Roles**

प्रत्येक report साठी roles select करा:

1. Report card मध्ये checkboxes दिसतील
2. **Admin**: ✅ Check = Admin ला report दिसेल
3. **Staff**: ✅ Check = Staff ला report दिसेल
4. **Customer**: ✅ Check = Customer ला report दिसेल
5. Checkbox change केले की automatically save होते

### **Step 3: Navbar Automatically Updates**

Navbar automatically permissions वरून reports show करते:

- जर report assigned असेल → Menu item दिसेल ✅
- जर report assigned नसेल → Menu item दिसणार नाही ❌

---

## 🎨 UI Features

### **Reports Management Tab**

- **Report Cards**: प्रत्येक report साठी card
- **Active Toggle**: Report enable/disable करा
- **Role Assignments**: Admin, Staff, Customer checkboxes
- **Auto-Save**: Checkbox change केले की automatically save

### **Report Card Information**

- **Icon**: Report icon (📊, 📈, 💰, etc.)
- **Display Name**: Report name (e.g., "Financial Reports")
- **Description**: Report description
- **URL**: Report page URL
- **Active Status**: Enable/Disable toggle
- **Role Assignments**: Checkboxes for each role

---

## 📋 Default Reports

System मध्ये default reports:

1. **General Reports** (`/reports`)
   - Default: Admin ✅, Staff ✅, Customer ❌

2. **Advanced Reports** (`/advanced-reports`)
   - Default: Admin ✅, Staff ✅, Customer ❌

3. **Expiry Report** (`/expiry-report`)
   - Default: Admin ✅, Staff ✅, Customer ❌

4. **Financial Reports** (`/advanced-reports#financial`)
   - Default: Admin ✅, Staff ❌, Customer ❌

5. **Retention Reports** (`/advanced-reports#retention`)
   - Default: Admin ✅, Staff ❌, Customer ❌

6. **Billing Reports** (`/advanced-reports#billing`)
   - Default: Admin ✅, Staff ❌, Customer ❌

7. **Growth Reports** (`/advanced-reports#growth`)
   - Default: Admin ✅, Staff ❌, Customer ❌

---

## ➕ नवीन Report Add करा

### **Step 1: Report Create करा**

**Option A: UI मध्ये (Future)**
- Reports Management Tab मध्ये "Add New Report" button
- Form fill करा
- Save करा

**Option B: Database मध्ये Direct**

```python
from app.database import SessionLocal
from app.services.report_service import create_report, assign_report_to_role

db = SessionLocal()

# Create report
report = create_report(db, {
    "name": "custom_report",
    "display_name": "Custom Report",
    "description": "My custom report description",
    "category": "custom",
    "url": "/custom-report",
    "icon": "📊",
    "sort_order": 10
})

# Assign to roles
assign_report_to_role(db, report.id, "admin", True)
assign_report_to_role(db, report.id, "staff", False)
assign_report_to_role(db, report.id, "customer", False)

db.close()
```

### **Step 2: Page Route Add करा**

```python
# app/main.py
@app.get("/custom-report", response_class=HTMLResponse)
async def custom_report_page(request: Request):
    user = get_user_or_redirect(request)
    if not user:
        return RedirectResponse(url=f"/login?redirect={request.url.path}", status_code=302)
    
    # Check if report is assigned to user's role
    db = SessionLocal()
    try:
        from app.services.report_service import get_role_reports
        reports = get_role_reports(db, user.role)
        report_names = [r.name for r in reports]
        if "custom_report" not in report_names:
            return RedirectResponse(url="/dashboard", status_code=302)
    finally:
        db.close()
    
    context = get_template_context(request, user)
    return templates.TemplateResponse("custom_report.html", context)
```

### **Step 3: Navbar Automatically Update होईल**

Navbar automatically `user_reports` वरून reports show करते:

```jinja2
{# templates/partials/navbar.html #}
{% for report in user_reports %}
    <a href="{{ report.url }}">{{ report.icon }} {{ report.display_name }}</a>
{% endfor %}
```

**No manual changes needed!** Navbar automatically shows assigned reports.

---

## 🔧 API Endpoints

### **Get All Reports (Admin)**
```
GET /api/reports-management/
Response: List of reports with assignments
```

### **Get Reports for Role**
```
GET /api/reports-management/role/{role}
Response: List of reports assigned to role
```

### **Bulk Assign Reports**
```
POST /api/reports-management/assign
Body: {
  "assignments": [
    {
      "report_id": 1,
      "roles": ["admin", "staff"]
    }
  ]
}
```

### **Initialize Default Reports**
```
POST /api/reports-management/initialize
Response: {"message": "Default reports initialized"}
```

---

## ✅ Features

1. **✅ UI Management**: Admin UI मध्ये reports manage करा
2. **✅ Role Assignment**: कोणता report कोणाला दाखवायचा ते select करा
3. **✅ Dynamic Navbar**: Navbar automatically assigned reports show करते
4. **✅ Active/Inactive**: Reports enable/disable करा
5. **✅ Auto-Save**: Checkbox change केले की automatically save

---

## 🎯 Example Workflow

### **Scenario: Financial Reports फक्त Admin ला दाखवा**

1. Admin → Reports Management Tab जा
2. "Financial Reports" card find करा
3. **Admin**: ✅ Check (already checked)
4. **Staff**: ❌ Uncheck
5. **Customer**: ❌ Uncheck (already unchecked)
6. Automatically save होते

**Result:**
- Admin: Financial Reports menu दिसेल ✅
- Staff: Financial Reports menu दिसणार नाही ❌
- Customer: Financial Reports menu दिसणार नाही ❌

---

## 📊 Database Structure

### **Reports Table**
- `id` - Report ID
- `name` - Unique name (e.g., "financial_reports")
- `display_name` - Display name (e.g., "Financial Reports")
- `description` - Description
- `category` - Category (financial, retention, etc.)
- `url` - Report page URL
- `icon` - Icon emoji
- `is_active` - Active status
- `sort_order` - Sort order

### **Report Assignments Table**
- `id` - Assignment ID
- `report_id` - Report ID
- `role` - Role (admin, staff, customer)
- `is_assigned` - Assignment status

---

## 🚀 Quick Start

1. **Initialize Reports**:
   - Admin → Reports Management
   - Click "Initialize Default Reports"

2. **Assign Reports**:
   - Check/Uncheck role checkboxes
   - Automatically save होते

3. **Check Navbar**:
   - Login करा different roles साठी
   - Navbar मध्ये assigned reports दिसतील

---

**आता Admin UI मध्ये reports manage करू शकता!** 🎉

