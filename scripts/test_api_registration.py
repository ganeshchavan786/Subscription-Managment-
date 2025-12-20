"""
Test Registration API directly
Run: python test_api_registration.py
"""
import requests
import json

API_BASE = "http://localhost:8008/api"

def test_registration():
    """Test registration via API"""
    print("=" * 60)
    print("Testing User Registration API")
    print("=" * 60)
    print()
    
    # Test data from terminal logs
    test_data = {
        "email": "ganeshachavan@gmail.com",
        "password": "Swami@996633",
        "confirm_password": "Swami@996633",
        "full_name": "Ganesh Chavan",
        "role": "customer"
    }
    
    print("Test Data:")
    print(f"  Email: {test_data['email']}")
    print(f"  Full Name: {test_data['full_name']}")
    print()
    
    try:
        print("Sending POST request to /api/auth/register...")
        response = requests.post(
            f"{API_BASE}/auth/register",
            json=test_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print()
        
        if response.status_code == 200:
            data = response.json()
            print("[OK] Registration successful!")
            print(f"  User ID: {data.get('id')}")
            print(f"  Email: {data.get('email')}")
            print(f"  Full Name: {data.get('full_name')}")
            print(f"  Role: {data.get('role')}")
            print(f"  Is Active: {data.get('is_active')}")
            print()
            print("Now check database:")
            print("  python check_users_in_db.py")
        else:
            print("[ERROR] Registration failed!")
            try:
                error_data = response.json()
                print(f"  Error: {error_data.get('detail', 'Unknown error')}")
            except:
                print(f"  Response: {response.text}")
        
    except requests.exceptions.ConnectionError:
        print("[ERROR] Cannot connect to server!")
        print("Make sure the application is running on port 8008")
        print("Run: python -m uvicorn app.main:app --reload --port 8008")
    except Exception as e:
        print(f"[ERROR] Error: {str(e)}")
    
    print()
    print("=" * 60)

if __name__ == "__main__":
    test_registration()

