"""
Test script to verify application builds and runs correctly
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test all critical imports"""
    print("Testing imports...")
    try:
        from app.database import init_db, SessionLocal
        print("[OK] Database module imported")
        
        from app.models.report import Report, ReportAssignment
        print("[OK] Report models imported")
        
        from app.services.report_service import (
            get_all_reports, create_report, initialize_default_reports
        )
        print("[OK] Report service imported")
        
        from app.controllers.report_controller import router
        print("[OK] Report controller imported")
        
        from app.main import app
        print("[OK] Main application imported")
        
        return True
    except Exception as e:
        print(f"[ERROR] Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_database():
    """Test database initialization"""
    print("\nTesting database...")
    try:
        from app.database import init_db, SessionLocal
        init_db()
        print("[OK] Database initialized")
        
        db = SessionLocal()
        print("[OK] Database session created")
        db.close()
        print("[OK] Database session closed")
        
        return True
    except Exception as e:
        print(f"[ERROR] Database error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_reports():
    """Test report service"""
    print("\nTesting report service...")
    try:
        from app.database import SessionLocal
        from app.services.report_service import get_all_reports, initialize_default_reports
        
        db = SessionLocal()
        try:
            # Initialize reports
            initialize_default_reports(db)
            print("[OK] Default reports initialized")
            
            # Get all reports
            reports = get_all_reports(db)
            print(f"[OK] Found {len(reports)} reports")
            
            return True
        finally:
            db.close()
    except Exception as e:
        print(f"[ERROR] Report service error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Application Build Test")
    print("=" * 50)
    
    results = []
    results.append(("Imports", test_imports()))
    results.append(("Database", test_database()))
    results.append(("Reports", test_reports()))
    
    print("\n" + "=" * 50)
    print("Test Results:")
    print("=" * 50)
    for name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{name}: {status}")
    
    all_passed = all(r[1] for r in results)
    print("\n" + "=" * 50)
    if all_passed:
        print("[SUCCESS] All tests passed! Application is ready.")
    else:
        print("[FAILED] Some tests failed. Please fix errors above.")
    print("=" * 50)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())

