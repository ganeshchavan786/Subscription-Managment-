"""
Test login API endpoint directly
"""
import requests
import json

def test_login():
    """Test login API"""
    print("=" * 60)
    print("Testing Login API")
    print("=" * 60)
    
    url = "http://127.0.0.1:8008/api/auth/login"
    
    # Test data
    login_data = {
        "email": "admin@test.com",
        "password": "Admin@123"
    }
    
    print(f"\nURL: {url}")
    print(f"Email: {login_data['email']}")
    print(f"Password: {login_data['password']}")
    print()
    
    try:
        response = requests.post(
            url,
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print("\n✅ Login Successful!")
            print(f"Token: {data.get('access_token', 'N/A')[:50]}...")
            print(f"User: {data.get('user', {}).get('email', 'N/A')}")
            print(f"Role: {data.get('user', {}).get('role', 'N/A')}")
            return True
        else:
            print(f"\n❌ Login Failed!")
            try:
                error_data = response.json()
                print(f"Error: {error_data}")
            except:
                print(f"Response Text: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n❌ Connection Error!")
        print("Make sure the server is running on http://127.0.0.1:8008")
        return False
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        return False

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("LOGIN API TEST")
    print("=" * 60)
    print()
    print("Make sure the server is running!")
    print("Run: python -m uvicorn app.main:app --reload --port 8008")
    print()
    
    test_login()

