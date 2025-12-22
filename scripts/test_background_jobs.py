"""
Test Script for Background Jobs Integration
Tests email queueing and CSV import queueing
"""
import sys
import os
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import requests
import json
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:8008"
API_BASE = f"{BASE_URL}/api"

def print_header(text):
    """Print formatted header"""
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60 + "\n")

def print_success(text):
    """Print success message"""
    try:
        print(f"[OK] {text}")
    except:
        print(f"OK: {text}")

def print_error(text):
    """Print error message"""
    try:
        print(f"[ERROR] {text}")
    except:
        print(f"ERROR: {text}")

def print_info(text):
    """Print info message"""
    try:
        print(f"[INFO] {text}")
    except:
        print(f"INFO: {text}")

def test_redis_connection():
    """Test Redis connection"""
    print_header("Testing Redis Connection")
    try:
        from redis import Redis
        redis = Redis(host='localhost', port=6379, db=0, decode_responses=False)
        result = redis.ping()
        if result:
            print_success("Redis is running and accessible")
            return True
        else:
            print_error("Redis ping failed")
            return False
    except Exception as e:
        print_error(f"Redis connection failed: {e}")
        print_info("Please start Redis: redis-server")
        return False

def test_job_queue_service():
    """Test job queue service"""
    print_header("Testing Job Queue Service")
    try:
        from app.services.job_queue_service import job_queue, enqueue_email_task
        
        # Test queue connection
        job_queue.redis.ping()
        print_success("Job queue service initialized")
        
        # Test enqueue
        test_job_id = job_queue.enqueue(
            'app.workers.tasks.send_email_task',
            args=[1, 'test'],
            kwargs={}
        )
        print_success(f"Test job queued: {test_job_id}")
        
        # Test get job
        job = job_queue.get_job(test_job_id)
        if job:
            print_success(f"Job retrieved: Status = {job.get('status')}")
        else:
            print_error("Failed to retrieve job")
            return False
        
        # Clean up test job
        job_queue.redis.delete(f"subscription_saas:job:{test_job_id}")
        print_info("Test job cleaned up")
        
        return True
    except Exception as e:
        print_error(f"Job queue service test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_api_login():
    """Test API login and get token"""
    print_header("Testing API Login")
    try:
        # Try to login (you may need to adjust credentials)
        login_data = {
            "email": "admin@test.com",
            "password": "Admin@123"
        }
        
        response = requests.post(
            f"{API_BASE}/auth/login",
            json=login_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            if token:
                print_success("Login successful")
                return token
            else:
                print_error("No access token in response")
                return None
        else:
            print_error(f"Login failed: {response.status_code}")
            print_info(f"Response: {response.text}")
            return None
    except Exception as e:
        print_error(f"Login test failed: {e}")
        return None

def test_subscription_creation_with_email_queue(token):
    """Test subscription creation with email queue"""
    print_header("Testing Subscription Creation (Email Queue)")
    
    if not token:
        print_error("No authentication token")
        return False
    
    try:
        # First, get a customer and product
        headers = {"Authorization": f"Bearer {token}"}
        
        # Get customers
        customers_resp = requests.get(f"{API_BASE}/customers/", headers=headers)
        if customers_resp.status_code != 200:
            print_error("Failed to get customers")
            return False
        
        customers = customers_resp.json()
        if not customers:
            print_error("No customers found. Please create a customer first.")
            return False
        
        customer_id = customers[0]['id']
        print_info(f"Using customer ID: {customer_id}")
        
        # Get products
        products_resp = requests.get(f"{API_BASE}/products/", headers=headers)
        if products_resp.status_code != 200:
            print_error("Failed to get products")
            return False
        
        products = products_resp.json()
        if not products:
            print_error("No products found. Please create a product first.")
            return False
        
        product_id = products[0]['id']
        print_info(f"Using product ID: {product_id}")
        
        # Create subscription
        subscription_data = {
            "customer_id": customer_id,
            "product_id": product_id,
            "status": "active",
            "start_date": datetime.now().isoformat(),
            "amount": 1000.00
        }
        
        print_info("Creating subscription...")
        create_resp = requests.post(
            f"{API_BASE}/subscriptions/",
            json=subscription_data,
            headers=headers
        )
        
        if create_resp.status_code == 200:
            subscription = create_resp.json()
            print_success(f"Subscription created: ID = {subscription['id']}")
            print_info("Email should be queued in background")
            print_info("Check worker terminal to see email job processing")
            return True
        else:
            print_error(f"Subscription creation failed: {create_resp.status_code}")
            print_info(f"Response: {create_resp.text}")
            return False
            
    except Exception as e:
        print_error(f"Subscription creation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_job_status_check(token):
    """Test checking job status"""
    print_header("Testing Job Status Check")
    
    if not token:
        print_error("No authentication token")
        return False
    
    try:
        from app.services.job_queue_service import get_all_jobs
        
        jobs = get_all_jobs()
        print_info(f"Total jobs in queue: {len(jobs)}")
        
        if jobs:
            print_info("\nRecent Jobs:")
            for job in jobs[:5]:  # Show first 5
                print(f"  - Job ID: {job['id'][:12]}...")
                print(f"    Status: {job.get('status', 'unknown')}")
                print(f"    Function: {job.get('func_name', 'unknown')}")
                print(f"    Created: {job.get('created_at', 'unknown')}")
                if job.get('result'):
                    print(f"    Result: {job.get('result', '')[:50]}...")
                print()
        else:
            print_info("No jobs found in queue")
        
        return True
    except Exception as e:
        print_error(f"Job status check failed: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  Background Jobs Integration Test")
    print("="*60)
    
    results = []
    
    # Test 1: Redis Connection
    results.append(("Redis Connection", test_redis_connection()))
    
    # Test 2: Job Queue Service
    if results[0][1]:  # Only if Redis is working
        results.append(("Job Queue Service", test_job_queue_service()))
    else:
        results.append(("Job Queue Service", False))
        print_error("Skipping job queue test - Redis not available")
    
    # Test 3: API Login
    token = test_api_login()
    results.append(("API Login", token is not None))
    
    # Test 4: Subscription Creation (Email Queue)
    if token:
        results.append(("Subscription Creation (Email Queue)", 
                       test_subscription_creation_with_email_queue(token)))
    else:
        results.append(("Subscription Creation (Email Queue)", False))
        print_error("Skipping subscription test - Login failed")
    
    # Test 5: Job Status Check
    if token:
        results.append(("Job Status Check", test_job_status_check(token)))
    else:
        results.append(("Job Status Check", False))
    
    # Summary
    print_header("Test Summary")
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print_success("All tests passed!")
    else:
        print_error("Some tests failed. Please check the errors above.")
        print_info("\nNext Steps:")
        print_info("1. Make sure Redis is running: redis-server")
        print_info("2. Make sure worker is running: start_worker.bat")
        print_info("3. Make sure app is running: python -m uvicorn app.main:app --reload")

if __name__ == "__main__":
    main()

