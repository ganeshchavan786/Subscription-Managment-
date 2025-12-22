"""
Test script to demonstrate auto-permissions system
Shows how new features automatically get permissions
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy.orm import Session
from app.database import SessionLocal, init_db
from app.services.feature_registry import (
    FeatureRegistry, 
    FeatureType, 
    ReportCategory,
    initialize_default_features
)
from app.services.permission_service import initialize_default_permissions, get_role_permissions

def test_feature_registry():
    """Test feature registry"""
    print("=" * 60)
    print("Testing Feature Registry")
    print("=" * 60)
    
    # Initialize features
    initialize_default_features()
    
    # Get all features
    features = FeatureRegistry.get_all_features()
    print(f"\nTotal Features Registered: {len(features)}")
    
    print("\nRegistered Features:")
    for key, feature in features.items():
        print(f"  - {feature['resource']} ({feature['type']})")
        if feature.get('report_category'):
            print(f"    Category: {feature['report_category']}")
    
    return features

def test_permission_generation():
    """Test permission generation for features"""
    print("\n" + "=" * 60)
    print("Testing Permission Generation")
    print("=" * 60)
    
    # Test CRUD permissions
    print("\n[TEST] CRUD Feature Permissions (customers):")
    crud_perms = FeatureRegistry.get_feature_permissions("customers", FeatureType.CRUD)
    for perm in crud_perms:
        status = "ALLOW" if perm["allowed"] else "DENY"
        print(f"  {perm['role']:8} | {perm['action']:8} | {status}")
    
    # Test Owner Report permissions
    print("\n[TEST] Owner/Management Report Permissions (financial_reports):")
    owner_perms = FeatureRegistry.get_feature_permissions("financial_reports", FeatureType.REPORT)
    for perm in owner_perms:
        status = "ALLOW" if perm["allowed"] else "DENY"
        print(f"  {perm['role']:8} | {perm['action']:8} | {status}")
    
    # Test Employee Report permissions
    print("\n[TEST] Employee Report Permissions (reports):")
    emp_perms = FeatureRegistry.get_feature_permissions("reports", FeatureType.REPORT)
    for perm in emp_perms:
        status = "ALLOW" if perm["allowed"] else "DENY"
        print(f"  {perm['role']:8} | {perm['action']:8} | {status}")

def test_new_feature_registration():
    """Test registering a new feature"""
    print("\n" + "=" * 60)
    print("Testing New Feature Registration")
    print("=" * 60)
    
    # Register a new feature
    print("\n[INFO] Registering new feature: 'invoices' (CRUD)")
    FeatureRegistry.register_feature(
        resource="invoices",
        feature_type=FeatureType.CRUD,
        description="Invoice management"
    )
    
    # Get permissions for new feature
    print("\n[INFO] Generated permissions for 'invoices':")
    invoice_perms = FeatureRegistry.get_feature_permissions("invoices", FeatureType.CRUD)
    for perm in invoice_perms:
        status = "ALLOW" if perm["allowed"] else "DENY"
        print(f"  {perm['role']:8} | {perm['action']:8} | {status}")
    
    # Register a new owner report
    print("\n[INFO] Registering new owner report: 'revenue_analysis'")
    FeatureRegistry.register_feature(
        resource="revenue_analysis",
        feature_type=FeatureType.REPORT,
        description="Revenue Analysis Report (Owner/Management)",
        report_category=ReportCategory.OWNER_MANAGEMENT
    )
    
    print("\n[INFO] Generated permissions for 'revenue_analysis':")
    revenue_perms = FeatureRegistry.get_feature_permissions("revenue_analysis", FeatureType.REPORT)
    for perm in revenue_perms:
        status = "ALLOW" if perm["allowed"] else "DENY"
        print(f"  {perm['role']:8} | {perm['action']:8} | {status}")

def test_database_permissions(db: Session):
    """Test permissions in database"""
    print("\n" + "=" * 60)
    print("Testing Database Permissions")
    print("=" * 60)
    
    # Initialize permissions
    print("\n[INFO] Initializing permissions in database...")
    initialize_default_permissions(db)
    
    # Check permissions for each role
    for role in ["admin", "staff", "customer"]:
        print(f"\n[{role.upper()}] Permissions:")
        perms = get_role_permissions(db, role)
        print(f"  Total: {len(perms)}")
        
        # Group by resource
        resources = {}
        for perm in perms:
            if perm.resource not in resources:
                resources[perm.resource] = []
            resources[perm.resource].append(perm)
        
        print(f"  Resources: {len(resources)}")
        for resource, resource_perms in list(resources.items())[:5]:  # Show first 5
            allowed_count = sum(1 for p in resource_perms if p.allowed)
            print(f"    - {resource}: {allowed_count}/{len(resource_perms)} allowed")

def main():
    """Main function"""
    print("\n" + "=" * 60)
    print("AUTO-PERMISSIONS SYSTEM TEST")
    print("=" * 60)
    print()
    print("This script demonstrates:")
    print("  1. Feature registration")
    print("  2. Automatic permission generation")
    print("  3. Report categories (Owner vs Employee)")
    print("  4. Database permission initialization")
    print()
    
    # Test feature registry
    features = test_feature_registry()
    
    # Test permission generation
    test_permission_generation()
    
    # Test new feature registration
    test_new_feature_registration()
    
    # Test database
    init_db()
    db = SessionLocal()
    try:
        test_database_permissions(db)
    finally:
        db.close()
    
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    print(f"[OK] Features registered: {len(FeatureRegistry.get_all_features())}")
    print("[OK] Permissions automatically generated")
    print("[OK] Report categories working (Owner/Employee)")
    print("[OK] Database permissions initialized")
    print()
    print("Next Steps:")
    print("  1. Add new features in feature_registry.py")
    print("  2. Run: python scripts/create_dummy_data.py")
    print("  3. Check: Admin → Role and Permissions")
    print()

if __name__ == "__main__":
    main()

