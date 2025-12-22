# 🔄 Auto-Permissions System Guide

## Overview

जेव्हा तुम्ही नवीन feature (CRUD, Menu, Report, Page) add करता, तेव्हा ते automatically Permissions मध्ये register होते.

## 🎯 Features

### 1. **Report Categories**

Reports दोन categories मध्ये divide केले आहेत:

#### Owner/Management Reports
- **Access**: फक्त Admin
- **Example**: Financial Reports, Revenue Reports, Profit & Loss
- **Use Case**: Sensitive business data जे फक्त owners/managers ला पाहिजे

#### Employee Reports  
- **Access**: Admin + Staff
- **Example**: General Reports, Advanced Reports, Expiry Report
- **Use Case**: Day-to-day operational reports

### 2. **Auto-Registration**

नवीन feature add करताना, ते automatically:
- Feature Registry मध्ये register होते
- Permissions automatically create होतात
- All roles साठी default permissions set होतात

## 📝 How to Add New Features

### Example 1: Add New CRUD Feature

```python
from app.services.feature_registry import FeatureRegistry, FeatureType

# Register new feature
FeatureRegistry.register_feature(
    resource="invoices",  # Resource name
    feature_type=FeatureType.CRUD,
    description="Invoice management"
)

# Permissions automatically created:
# - invoices.view (admin: True, staff: True, customer: False)
# - invoices.create (admin: True, staff: True, customer: False)
# - invoices.update (admin: True, staff: True, customer: False)
# - invoices.delete (admin: True, staff: True, customer: False)
# - invoices.import (admin: True, staff: True, customer: False)
```

### Example 2: Add New Menu Item

```python
FeatureRegistry.register_feature(
    resource="invoices",
    feature_type=FeatureType.MENU,
    description="Invoices menu"
)

# Permission automatically created:
# - invoices.view (for menu visibility)
```

### Example 3: Add Owner/Management Report

```python
from app.services.feature_registry import ReportCategory

FeatureRegistry.register_feature(
    resource="financial_summary",
    feature_type=FeatureType.REPORT,
    description="Financial Summary Report (Owner/Management)",
    report_category=ReportCategory.OWNER_MANAGEMENT
)

# Permissions automatically created:
# - financial_summary.view (admin: True, staff: False, customer: False)
# - financial_summary.create (admin: True, staff: False, customer: False)
# - financial_summary.export (admin: True, staff: False, customer: False)
# - financial_summary.delete (admin: True, staff: False, customer: False)
```

### Example 4: Add Employee Report

```python
FeatureRegistry.register_feature(
    resource="daily_sales",
    feature_type=FeatureType.REPORT,
    description="Daily Sales Report",
    report_category=ReportCategory.EMPLOYEE
)

# Permissions automatically created:
# - daily_sales.view (admin: True, staff: True, customer: False)
# - daily_sales.create (admin: True, staff: False, customer: False)
# - daily_sales.export (admin: True, staff: False, customer: False)
# - daily_sales.delete (admin: True, staff: False, customer: False)
```

### Example 5: Custom Permissions

```python
FeatureRegistry.register_feature(
    resource="sensitive_data",
    feature_type=FeatureType.CRUD,
    description="Sensitive Data Management",
    custom_permissions={
        "admin": {"view": True, "create": True, "update": True, "delete": True},
        "staff": {"view": True, "create": False, "update": False, "delete": False},
        "customer": {"view": False, "create": False, "update": False, "delete": False}
    }
)
```

## 🔧 Implementation Steps

### Step 1: Register Feature

Add to `app/services/feature_registry.py` in `initialize_default_features()`:

```python
def initialize_default_features():
    # ... existing features ...
    
    # Add your new feature
    FeatureRegistry.register_feature(
        resource="your_resource",
        feature_type=FeatureType.CRUD,  # or MENU, REPORT, PAGE
        description="Your feature description",
        report_category=ReportCategory.EMPLOYEE  # Only for reports
    )
```

### Step 2: Initialize Permissions

Run permission initialization:

```python
from app.database import SessionLocal
from app.services.permission_service import initialize_default_permissions

db = SessionLocal()
initialize_default_permissions(db)
db.close()
```

Or use the script:
```bash
python scripts/create_dummy_data.py
```

### Step 3: Use in Templates

In your template (e.g., `navbar.html`):

```jinja2
{% if has_permission('your_resource', 'view') %}
    <a href="/your-resource">Your Resource</a>
{% endif %}
```

### Step 4: Use in Controllers

In your controller:

```python
from app.utils.permissions import require_permission

@router.get("/your-resource")
def get_your_resource(
    current_user: User = Depends(require_permission("your_resource", "view"))
):
    # Your code
    pass
```

## 📊 Report Categories

### Owner/Management Reports
- **Who can access**: Admin only
- **Use cases**: 
  - Financial summaries
  - Revenue analysis
  - Profit & Loss
  - Business intelligence
  - Strategic reports

### Employee Reports
- **Who can access**: Admin + Staff
- **Use cases**:
  - Daily operations
  - Customer reports
  - Subscription reports
  - Operational analytics

### Public Reports
- **Who can access**: Admin + Staff + Customer
- **Use cases**:
  - Public dashboards
  - General statistics

## 🎨 Default Permissions Matrix

| Feature Type | Admin | Staff | Customer |
|--------------|-------|-------|----------|
| **CRUD** | Full (view, create, update, delete, import) | Full | None |
| **Menu** | View | View | None |
| **Report (Employee)** | Full | View only | None |
| **Report (Owner)** | Full | None | None |
| **Page** | View | View | None |

## 🔍 Checking Registered Features

```python
from app.services.feature_registry import FeatureRegistry

# Get all features
features = FeatureRegistry.get_all_features()
print(features)

# Get permissions for a feature
from app.services.feature_registry import FeatureType
perms = FeatureRegistry.get_feature_permissions("customers", FeatureType.CRUD)
print(perms)
```

## ✅ Best Practices

1. **Always register features** before using them
2. **Use appropriate report categories** for sensitive data
3. **Test permissions** after adding new features
4. **Document custom permissions** if you override defaults
5. **Run permission initialization** after adding features

## 🚀 Quick Start

1. **Add feature registration** in `feature_registry.py`
2. **Run**: `python scripts/create_dummy_data.py`
3. **Check**: Admin → Role and Permissions
4. **Use**: `has_permission('resource', 'action')` in templates

---

**आता नवीन features automatically Permissions मध्ये येतील!** 🎉
