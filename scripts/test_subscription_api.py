#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Subscription API Endpoint

This script tests the /api/subscriptions/ endpoint to identify the 500 error.
It simulates an API call and shows detailed error information.

Usage:
    python scripts/test_subscription_api.py
"""

import sys
import os
from pathlib import Path

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from fastapi.testclient import TestClient
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.services.auth_service import create_access_token
import json

def test_subscription_endpoint():
    """Test the subscription endpoint"""
    print("=" * 80)
    print("Testing /api/subscriptions/ Endpoint")
    print("=" * 80)
    
    client = TestClient(app)
    
    # Get admin user for authentication
    db = SessionLocal()
    try:
        admin_user = db.query(User).filter(User.role == 'admin').first()
        if not admin_user:
            print("[ERROR] No admin user found. Cannot test authenticated endpoint.")
            return False
        
        # Create access token
        token = create_access_token(data={"sub": admin_user.email})
        print(f"[OK] Created access token for user: {admin_user.email}")
        
        # Test endpoint with authentication
        print("\n[TEST] Calling GET /api/subscriptions/")
        response = client.get(
            "/api/subscriptions/",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        print(f"[INFO] Status Code: {response.status_code}")
        print(f"[INFO] Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Request successful!")
            print(f"[INFO] Number of subscriptions: {len(data) if isinstance(data, list) else 'N/A'}")
            if isinstance(data, list) and len(data) > 0:
                print(f"[INFO] First subscription keys: {list(data[0].keys())}")
            return True
        else:
            print(f"[ERROR] Request failed with status {response.status_code}")
            try:
                error_data = response.json()
                print(f"[ERROR] Error response: {json.dumps(error_data, indent=2)}")
            except:
                print(f"[ERROR] Error response (text): {response.text}")
            return False
            
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()

def test_without_auth():
    """Test endpoint without authentication"""
    print("\n" + "=" * 80)
    print("Testing /api/subscriptions/ Without Authentication")
    print("=" * 80)
    
    client = TestClient(app)
    
    response = client.get("/api/subscriptions/")
    print(f"[INFO] Status Code: {response.status_code}")
    
    if response.status_code == 401:
        print("[OK] Correctly returns 401 Unauthorized without auth")
        return True
    else:
        print(f"[WARN] Expected 401, got {response.status_code}")
        return False

if __name__ == '__main__':
    print("=" * 80)
    print("Subscription API Test Script")
    print("=" * 80)
    print()
    
    # Test without auth
    test_without_auth()
    
    # Test with auth
    success = test_subscription_endpoint()
    
    print("\n" + "=" * 80)
    if success:
        print("[OK] All tests passed!")
    else:
        print("[ERROR] Tests failed. Check errors above.")
    print("=" * 80)
    
    sys.exit(0 if success else 1)

