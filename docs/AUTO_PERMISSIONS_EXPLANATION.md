# 🔄 Auto-Permissions System - सोपी स्पष्टीकरण

## 📋 काय होणार आहे?

### 1. **Report Categories (Reports चे प्रकार)**

Reports दोन categories मध्ये divide केले:

#### 🏢 Owner/Management Reports (मालक/व्यवस्थापन रिपोर्ट्स)
- **कोण पाहू शकतो**: फक्त Admin
- **उदाहरण**: 
  - Financial Reports (आर्थिक रिपोर्ट्स)
  - Revenue Reports (महसूल रिपोर्ट्स)
  - Profit & Loss (नफा-तोटा)
- **कशासाठी**: Sensitive business data जे फक्त owners/managers ला पाहिजे
- **Permissions**: 
  - Admin: सर्व (view, create, export, delete)
  - Staff: काहीही नाही
  - Customer: काहीही नाही

#### 👥 Employee Reports (कर्मचारी रिपोर्ट्स)
- **कोण पाहू शकतो**: Admin + Staff
- **उदाहरण**: 
  - General Reports (सामान्य रिपोर्ट्स)
  - Advanced Reports (प्रगत रिपोर्ट्स)
  - Expiry Report (समाप्ती रिपोर्ट)
- **कशासाठी**: Day-to-day operational reports
- **Permissions**: 
  - Admin: सर्व (view, create, export, delete)
  - Staff: फक्त View (create, export, delete नाही)
  - Customer: काहीही नाही

---

## 🚀 Auto-Permissions System कसे काम करते?

### **समजा तुम्ही नवीन Feature Add करता:**

#### **पूर्वी (जुने तंत्र):**
1. Feature add करा (CRUD, Menu, Report)
2. Manual permissions add करा database मध्ये
3. सर्व roles साठी permissions manually set करा
4. Navbar मध्ये manually check करा

**समस्या**: हर वेळेला manually करावे लागत होते!

#### **आता (नवीन तंत्र):**
1. Feature register करा `feature_registry.py` मध्ये
2. **Automatic**: Permissions automatically create होतात
3. **Automatic**: सर्व roles साठी default permissions set होतात
4. **Automatic**: Navbar मध्ये automatically show/hide होते

**फायदा**: एकदा register केले की सर्व काही automatic!

---

## 📝 Step-by-Step Example

### **Example 1: नवीन CRUD Feature Add करा (Invoices)**

#### Step 1: Feature Register करा
```python
# app/services/feature_registry.py मध्ये
FeatureRegistry.register_feature(
    resource="invoices",  # Feature चे नाव
    feature_type=FeatureType.CRUD,  # Type: CRUD
    description="Invoice management"  # Description
)
```

#### Step 2: Permissions Automatic Create होतील
```
✅ invoices.view (admin: True, staff: True, customer: False)
✅ invoices.create (admin: True, staff: True, customer: False)
✅ invoices.update (admin: True, staff: True, customer: False)
✅ invoices.delete (admin: True, staff: True, customer: False)
✅ invoices.import (admin: True, staff: True, customer: False)
```

#### Step 3: Database मध्ये Save करा
```bash
python scripts/create_dummy_data.py
```

#### Step 4: Navbar मध्ये Use करा
```jinja2
{# templates/partials/navbar.html मध्ये #}
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

**Result**: 
- Admin: Invoices menu दिसेल ✅
- Staff: Invoices menu दिसेल ✅
- Customer: Invoices menu दिसणार नाही ❌

---

### **Example 2: Owner Report Add करा (Financial Summary)**

#### Step 1: Feature Register करा
```python
FeatureRegistry.register_feature(
    resource="financial_summary",
    feature_type=FeatureType.REPORT,
    description="Financial Summary (Owner/Management)",
    report_category=ReportCategory.OWNER_MANAGEMENT  # Owner category
)
```

#### Step 2: Permissions Automatic Create होतील
```
✅ financial_summary.view (admin: True, staff: False, customer: False)
✅ financial_summary.create (admin: True, staff: False, customer: False)
✅ financial_summary.export (admin: True, staff: False, customer: False)
✅ financial_summary.delete (admin: True, staff: False, customer: False)
```

**Result**: 
- Admin: Financial Summary report पाहू शकतो ✅
- Staff: Financial Summary report पाहू शकत नाही ❌
- Customer: Financial Summary report पाहू शकत नाही ❌

---

### **Example 3: Employee Report Add करा (Daily Sales)**

#### Step 1: Feature Register करा
```python
FeatureRegistry.register_feature(
    resource="daily_sales",
    feature_type=FeatureType.REPORT,
    description="Daily Sales Report",
    report_category=ReportCategory.EMPLOYEE  # Employee category
)
```

#### Step 2: Permissions Automatic Create होतील
```
✅ daily_sales.view (admin: True, staff: True, customer: False)
✅ daily_sales.create (admin: True, staff: False, customer: False)
✅ daily_sales.export (admin: True, staff: False, customer: False)
✅ daily_sales.delete (admin: True, staff: False, customer: False)
```

**Result**: 
- Admin: Daily Sales report पाहू शकतो + create/export/delete करू शकतो ✅
- Staff: Daily Sales report फक्त view करू शकतो (create/export/delete नाही) ✅
- Customer: Daily Sales report पाहू शकत नाही ❌

---

## 🎯 काय फायदे आहेत?

### 1. **Automatic Permission Creation**
- नवीन feature add केले की permissions automatically create होतात
- Manual work नाही करावे लागत

### 2. **Report Categories**
- Owner reports: फक्त Admin
- Employee reports: Admin + Staff
- Easy to manage sensitive data

### 3. **Consistent Permissions**
- सर्व features साठी consistent permissions
- Default permissions automatically set

### 4. **Easy to Add New Features**
- एकदा register केले की सर्व काही automatic
- Navbar, permissions, access control - सर्व automatic

---

## 📊 Permission Matrix (Default)

| Feature Type | Admin | Staff | Customer |
|--------------|-------|-------|----------|
| **CRUD** | Full (view, create, update, delete, import) | Full | None |
| **Menu** | View | View | None |
| **Report (Employee)** | Full | View only | None |
| **Report (Owner)** | Full | None | None |
| **Page** | View | View | None |

---

## 🔧 कसे Use करावे?

### **Step 1: Feature Register करा**

`app/services/feature_registry.py` मध्ये `initialize_default_features()` function मध्ये add करा:

```python
def initialize_default_features():
    # ... existing features ...
    
    # Add your new feature
    FeatureRegistry.register_feature(
        resource="your_feature_name",
        feature_type=FeatureType.CRUD,  # or MENU, REPORT, PAGE
        description="Your feature description",
        report_category=ReportCategory.EMPLOYEE  # Only for reports
    )
```

### **Step 2: Permissions Initialize करा**

```bash
python scripts/create_dummy_data.py
```

किंवा Python मध्ये:
```python
from app.database import SessionLocal
from app.services.permission_service import initialize_default_permissions

db = SessionLocal()
initialize_default_permissions(db)
db.close()
```

### **Step 3: Check करा**

1. Login करा Admin म्हणून
2. Admin → Role and Permissions जा
3. नवीन permissions दिसतील

### **Step 4: Use करा Templates मध्ये**

```jinja2
{# Navbar मध्ये #}
{% if has_permission('your_feature', 'view') %}
    <a href="/your-feature">Your Feature</a>
{% endif %}
```

---

## 📋 Real-World Examples

### **Example 1: Invoices CRUD Add करा**

```python
# Register
FeatureRegistry.register_feature(
    resource="invoices",
    feature_type=FeatureType.CRUD,
    description="Invoice management"
)

# Result:
# - invoices.view, create, update, delete, import permissions created
# - Admin: All permissions
# - Staff: All permissions
# - Customer: No permissions
```

### **Example 2: Owner Financial Report Add करा**

```python
# Register
FeatureRegistry.register_feature(
    resource="profit_loss",
    feature_type=FeatureType.REPORT,
    description="Profit & Loss Report (Owner)",
    report_category=ReportCategory.OWNER_MANAGEMENT
)

# Result:
# - profit_loss.view, create, export, delete permissions created
# - Admin: All permissions
# - Staff: No permissions (Owner report)
# - Customer: No permissions
```

### **Example 3: Employee Daily Report Add करा**

```python
# Register
FeatureRegistry.register_feature(
    resource="daily_operations",
    feature_type=FeatureType.REPORT,
    description="Daily Operations Report",
    report_category=ReportCategory.EMPLOYEE
)

# Result:
# - daily_operations.view, create, export, delete permissions created
# - Admin: All permissions
# - Staff: View only (Employee report)
# - Customer: No permissions
```

---

## ✅ Summary

### **काय होणार:**
1. ✅ नवीन feature add केले की permissions automatic create होतील
2. ✅ Reports दोन categories मध्ये (Owner vs Employee)
3. ✅ Navbar automatically show/hide होईल permissions वरून
4. ✅ Manual work कमी, automatic work जास्त

### **कसे:**
1. `feature_registry.py` मध्ये feature register करा
2. `create_dummy_data.py` run करा
3. Permissions automatically database मध्ये save होतील
4. Templates मध्ये `has_permission()` use करा

### **फायदे:**
- ⚡ Fast: Automatic permission creation
- 🔒 Secure: Proper access control
- 📊 Organized: Report categories
- 🎯 Consistent: Same pattern for all features

---

**आता नवीन features add केले की सर्व काही automatic होईल!** 🎉

