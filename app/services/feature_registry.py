"""
Feature Registry - Auto-register new features and their permissions
When a new feature (CRUD, menu, report) is added, it automatically gets registered
"""
from typing import Dict, List, Optional
from enum import Enum

class ReportCategory(Enum):
    """Report categories for access control"""
    OWNER_MANAGEMENT = "owner_management"  # Only for owners/managers
    EMPLOYEE = "employee"  # For employees/staff
    PUBLIC = "public"  # For all users

class FeatureType(Enum):
    """Types of features"""
    CRUD = "crud"  # Create, Read, Update, Delete operations
    MENU = "menu"  # Navigation menu item
    REPORT = "report"  # Report page
    PAGE = "page"  # Regular page

class FeatureRegistry:
    """Registry for all features in the system"""
    
    # Default permissions for each role
    DEFAULT_ROLE_PERMISSIONS = {
        "admin": {
            "crud": {"view": True, "create": True, "update": True, "delete": True, "import": True},
            "menu": {"view": True},
            "report": {"view": True, "create": True, "export": True, "delete": True},
            "page": {"view": True}
        },
        "staff": {
            "crud": {"view": True, "create": True, "update": True, "delete": True, "import": True},
            "menu": {"view": True},
            "report": {"view": True, "create": False, "export": False, "delete": False},
            "page": {"view": True}
        },
        "customer": {
            "crud": {"view": False, "create": False, "update": False, "delete": False, "import": False},
            "menu": {"view": False},
            "report": {"view": False, "create": False, "export": False, "delete": False},
            "page": {"view": False}
        }
    }
    
    # Report category permissions
    REPORT_CATEGORY_PERMISSIONS = {
        ReportCategory.OWNER_MANAGEMENT: {
            "admin": {"view": True, "create": True, "export": True, "delete": True},
            "staff": {"view": False, "create": False, "export": False, "delete": False},
            "customer": {"view": False, "create": False, "export": False, "delete": False}
        },
        ReportCategory.EMPLOYEE: {
            "admin": {"view": True, "create": True, "export": True, "delete": True},
            "staff": {"view": True, "create": False, "export": False, "delete": False},
            "customer": {"view": False, "create": False, "export": False, "delete": False}
        },
        ReportCategory.PUBLIC: {
            "admin": {"view": True, "create": True, "export": True, "delete": True},
            "staff": {"view": True, "create": False, "export": False, "delete": False},
            "customer": {"view": True, "create": False, "export": False, "delete": False}
        }
    }
    
    # Registered features
    _features: Dict[str, Dict] = {}
    
    @classmethod
    def register_feature(
        cls,
        resource: str,
        feature_type: FeatureType,
        description: str = "",
        report_category: Optional[ReportCategory] = None,
        custom_permissions: Optional[Dict[str, Dict[str, bool]]] = None
    ):
        """
        Register a new feature
        
        Args:
            resource: Resource name (e.g., "customers", "financial_reports")
            feature_type: Type of feature (CRUD, MENU, REPORT, PAGE)
            description: Human-readable description
            report_category: For reports only - category (OWNER_MANAGEMENT, EMPLOYEE, PUBLIC)
            custom_permissions: Custom permissions override (optional)
        """
        feature_key = f"{resource}_{feature_type.value}"
        
        cls._features[feature_key] = {
            "resource": resource,
            "type": feature_type.value,
            "description": description,
            "report_category": report_category.value if report_category else None,
            "custom_permissions": custom_permissions,
            "registered": True
        }
    
    @classmethod
    def get_feature_permissions(cls, resource: str, feature_type: FeatureType) -> List[Dict]:
        """
        Get permissions for a feature
        
        Returns:
            List of permission dictionaries for all roles
        """
        feature_key = f"{resource}_{feature_type.value}"
        feature = cls._features.get(feature_key, {})
        
        permissions = []
        
        # Check if it's a report with category
        if feature_type == FeatureType.REPORT and feature.get("report_category"):
            category = ReportCategory(feature.get("report_category"))
            category_perms = cls.REPORT_CATEGORY_PERMISSIONS.get(category, {})
            
            for role in ["admin", "staff", "customer"]:
                role_perms = category_perms.get(role, {})
                for action, allowed in role_perms.items():
                    permissions.append({
                        "role": role,
                        "resource": resource,
                        "action": action,
                        "allowed": allowed
                    })
        else:
            # Use default permissions based on feature type
            type_perms = cls.DEFAULT_ROLE_PERMISSIONS
            
            # Get actions based on feature type
            if feature_type == FeatureType.CRUD:
                actions = ["view", "create", "update", "delete", "import"]
            elif feature_type == FeatureType.REPORT:
                actions = ["view", "create", "export", "delete"]
            elif feature_type == FeatureType.MENU:
                actions = ["view"]
            elif feature_type == FeatureType.PAGE:
                actions = ["view"]
            else:
                actions = ["view"]
            
            for role in ["admin", "staff", "customer"]:
                role_defaults = type_perms.get(role, {}).get(feature_type.value, {})
                for action in actions:
                    allowed = role_defaults.get(action, False)
                    
                    # Check for custom permissions override
                    if feature.get("custom_permissions"):
                        custom_role = feature["custom_permissions"].get(role, {})
                        if action in custom_role:
                            allowed = custom_role[action]
                    
                    permissions.append({
                        "role": role,
                        "resource": resource,
                        "action": action,
                        "allowed": allowed
                    })
        
        return permissions
    
    @classmethod
    def get_all_features(cls) -> Dict[str, Dict]:
        """Get all registered features"""
        return cls._features.copy()
    
    @classmethod
    def get_all_permissions(cls) -> List[Dict]:
        """Get all permissions for all registered features"""
        all_permissions = []
        
        for feature_key, feature in cls._features.items():
            resource = feature["resource"]
            feature_type = FeatureType(feature["type"])
            perms = cls.get_feature_permissions(resource, feature_type)
            all_permissions.extend(perms)
        
        return all_permissions

# Initialize default features
def initialize_default_features():
    """Register all default features in the system"""
    from app.services.feature_registry import FeatureRegistry, FeatureType, ReportCategory
    
    # CRUD Features
    FeatureRegistry.register_feature("customers", FeatureType.CRUD, "Customer management")
    FeatureRegistry.register_feature("products", FeatureType.CRUD, "Product management")
    FeatureRegistry.register_feature("subscriptions", FeatureType.CRUD, "Subscription management")
    FeatureRegistry.register_feature("users", FeatureType.CRUD, "User management")
    
    # Menu Features
    FeatureRegistry.register_feature("customers", FeatureType.MENU, "Customers menu")
    FeatureRegistry.register_feature("products", FeatureType.MENU, "Products menu")
    FeatureRegistry.register_feature("subscriptions", FeatureType.MENU, "Subscriptions menu")
    FeatureRegistry.register_feature("reports", FeatureType.MENU, "Reports menu")
    FeatureRegistry.register_feature("admin", FeatureType.MENU, "Admin menu")
    FeatureRegistry.register_feature("users", FeatureType.MENU, "Users menu")
    FeatureRegistry.register_feature("permissions", FeatureType.MENU, "Permissions menu")
    
    # Report Features - Categorized
    FeatureRegistry.register_feature(
        "reports",
        FeatureType.REPORT,
        "General Reports",
        report_category=ReportCategory.EMPLOYEE
    )
    FeatureRegistry.register_feature(
        "advanced_reports",
        FeatureType.REPORT,
        "Advanced Reports",
        report_category=ReportCategory.EMPLOYEE
    )
    FeatureRegistry.register_feature(
        "expiry_report",
        FeatureType.REPORT,
        "Expiry Report",
        report_category=ReportCategory.EMPLOYEE
    )
    
    # Owner/Management Reports (examples - add your own)
    FeatureRegistry.register_feature(
        "financial_reports",
        FeatureType.REPORT,
        "Financial Reports (Owner/Management)",
        report_category=ReportCategory.OWNER_MANAGEMENT
    )
    FeatureRegistry.register_feature(
        "revenue_reports",
        FeatureType.REPORT,
        "Revenue Reports (Owner/Management)",
        report_category=ReportCategory.OWNER_MANAGEMENT
    )
    FeatureRegistry.register_feature(
        "profit_loss",
        FeatureType.REPORT,
        "Profit & Loss Report (Owner/Management)",
        report_category=ReportCategory.OWNER_MANAGEMENT
    )
    
    # Page Features
    FeatureRegistry.register_feature("dashboard", FeatureType.PAGE, "Dashboard page")
    FeatureRegistry.register_feature("profile", FeatureType.PAGE, "Profile page")
    FeatureRegistry.register_feature("admin", FeatureType.PAGE, "Admin page")
    FeatureRegistry.register_feature("permissions", FeatureType.PAGE, "Permissions page")

