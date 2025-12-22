# ⚡ Quick Guide - Auto-Permissions System

## 🎯 मुख्य गोष्टी

### 1. **Reports दोन प्रकारचे:**

```
📊 Owner/Management Reports
   └─ फक्त Admin पाहू शकतो
   └─ Example: Financial Reports, Revenue Reports

📊 Employee Reports  
   └─ Admin + Staff पाहू शकतात
   └─ Example: General Reports, Daily Reports
```

### 2. **Auto-Permissions:**

```
नवीन Feature Add करा
        ↓
Feature Register करा (एकदा)
        ↓
Permissions Automatic Create होतील
        ↓
Database मध्ये Automatic Save होतील
        ↓
Navbar मध्ये Automatic Show/Hide होईल
```

---

## 📝 Example - Step by Step

### **समजा तुम्ही "Invoices" Feature Add करता:**

#### **Step 1: Register करा**
```python
FeatureRegistry.register_feature(
    resource="invoices",
    feature_type=FeatureType.CRUD
)
```

#### **Step 2: Permissions Automatic**
```
✅ invoices.view → Admin: ✅, Staff: ✅, Customer: ❌
✅ invoices.create → Admin: ✅, Staff: ✅, Customer: ❌
✅ invoices.update → Admin: ✅, Staff: ✅, Customer: ❌
✅ invoices.delete → Admin: ✅, Staff: ✅, Customer: ❌
```

#### **Step 3: Database Save**
```bash
python scripts/create_dummy_data.py
```

#### **Step 4: Navbar मध्ये**
```jinja2
{% if has_permission('invoices', 'view') %}
    <a href="/invoices">Invoices</a>
{% endif %}
```

**Result**: 
- Admin: Invoices menu दिसेल ✅
- Staff: Invoices menu दिसेल ✅
- Customer: Invoices menu दिसणार नाही ❌

---

## 🔄 Owner vs Employee Reports

### **Owner Report Example:**
```python
FeatureRegistry.register_feature(
    resource="financial_summary",
    feature_type=FeatureType.REPORT,
    report_category=ReportCategory.OWNER_MANAGEMENT
)
```

**Permissions:**
- Admin: ✅ सर्व (view, create, export, delete)
- Staff: ❌ काहीही नाही
- Customer: ❌ काहीही नाही

### **Employee Report Example:**
```python
FeatureRegistry.register_feature(
    resource="daily_sales",
    feature_type=FeatureType.REPORT,
    report_category=ReportCategory.EMPLOYEE
)
```

**Permissions:**
- Admin: ✅ सर्व (view, create, export, delete)
- Staff: ✅ फक्त View (create/export/delete नाही)
- Customer: ❌ काहीही नाही

---

## ✅ काय फायदे?

1. **⚡ Fast**: Manual permissions add करावे लागत नाहीत
2. **🔒 Secure**: Proper access control automatic
3. **📊 Organized**: Reports categories (Owner vs Employee)
4. **🎯 Consistent**: सर्व features साठी same pattern

---

## 🚀 Quick Start

1. **Feature Register करा**: `feature_registry.py` मध्ये
2. **Permissions Initialize करा**: `python scripts/create_dummy_data.py`
3. **Check करा**: Admin → Role and Permissions
4. **Use करा**: Templates मध्ये `has_permission()`

---

**एकदा register केले की सर्व काही automatic!** 🎉

