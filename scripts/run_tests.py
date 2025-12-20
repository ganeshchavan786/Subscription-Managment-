"""
Test Runner for User Registration
Run this script to test user registration functionality
"""
import sys
import subprocess
import os

def run_tests():
    """Run pytest tests"""
    print("=" * 60)
    print("🧪 Running User Registration Tests")
    print("=" * 60)
    print()
    
    # Run pytest
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/test_user_registration.py", "-v", "--tb=short"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )
    
    print()
    print("=" * 60)
    if result.returncode == 0:
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed!")
    print("=" * 60)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(run_tests())

