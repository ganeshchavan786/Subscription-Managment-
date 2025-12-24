"""
Comprehensive Customer CRUD Test Script
Tests: 25 Create, 25 Update, 5 Delete operations
Verifies: Audit logs for all operations

Usage:
    python scripts/test_customer_crud_comprehensive.py
"""

import sys
import os
from pathlib import Path
import random
import string
from datetime import datetime

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.database import SessionLocal
from app.models.customer import Customer
from app.models.audit_trail import AuditTrail
from app.services.auth_service import create_access_token
from sqlalchemy import func
import requests
import json
import time

# Configuration
API_BASE = "http://localhost:8009/api"
TEST_USER_EMAIL = "admin@example.com"  # Change if needed
TEST_USER_PASSWORD = "admin123"  # Change if needed

# Colors for console output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_success(msg):
    print(f"{Colors.GREEN}✅ {msg}{Colors.RESET}")

def print_error(msg):
    print(f"{Colors.RED}❌ {msg}{Colors.RESET}")

def print_info(msg):
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.RESET}")

def print_warning(msg):
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.RESET}")

def print_header(msg):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{msg}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def generate_random_string(length=8):
    """Generate random string"""
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))

def generate_test_customer_data(index):
    """Generate test customer data with all new fields"""
    customer_types = ['B2B', 'B2C', 'Individual']
    customer_tiers = ['Premium', 'Standard', 'Basic', 'Enterprise']
    cities = ['Mumbai', 'Delhi', 'Bangalore', 'Pune', 'Hyderabad']
    states = ['Maharashtra', 'Delhi', 'Karnataka', 'Telangana', 'Gujarat']
    
    # Generate valid GST number format (for testing)
    state_code = random.choice(['27', '09', '29', '36', '24'])
    pan_part = ''.join(random.choices(string.ascii_uppercase, k=5)) + ''.join(random.choices(string.digits, k=4)) + random.choice(string.ascii_uppercase)
    gst_number = f"{state_code}{pan_part}Z{random.choice(string.ascii_uppercase + string.digits)}"
    
    return {
        "name": f"Test Customer {index}",
        "email": f"testcustomer{index}_{generate_random_string(6)}@example.com",
        "phone": f"+91 {random.randint(9000000000, 9999999999)}",
        "address": f"Test Address {index}, Street {random.randint(1, 100)}",
        "is_active": True,
        "company_name": f"Test Company {index} Pvt Ltd" if index % 2 == 0 else None,
        "contact_person": f"Contact Person {index}",
        "city": random.choice(cities),
        "state": random.choice(states),
        "pincode": str(random.randint(400000, 499999)),
        "customer_type": random.choice(customer_types),
        "gst_number": gst_number if index % 3 == 0 else None,  # Some with GST, some without
        "alternate_email": f"alt{index}_{generate_random_string(6)}@example.com" if index % 2 == 0 else None,
        "alternate_phone": f"+91 {random.randint(8000000000, 8999999999)}" if index % 3 == 0 else None,
        "customer_tier": random.choice(customer_tiers)
    }

def login_and_get_token():
    """Login and get access token"""
    try:
        response = requests.post(
            f"{API_BASE}/auth/login",
            json={
                "email": TEST_USER_EMAIL,
                "password": TEST_USER_PASSWORD
            },
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            token = data.get("access_token")
            if token:
                print_success(f"Login successful: {TEST_USER_EMAIL}")
                return token
            else:
                print_error("No access token in response")
                return None
        else:
            print_error(f"Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print_error(f"Login error: {e}")
        return None

def create_customer(token, customer_data):
    """Create a customer via API"""
    try:
        response = requests.post(
            f"{API_BASE}/customers/",
            json=customer_data,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )
        
        if response.status_code == 200 or response.status_code == 201:
            return response.json()
        else:
            print_error(f"Create failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print_error(f"Create error: {e}")
        return None

def update_customer(token, customer_id, update_data):
    """Update a customer via API"""
    try:
        response = requests.put(
            f"{API_BASE}/customers/{customer_id}",
            json=update_data,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print_error(f"Update failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print_error(f"Update error: {e}")
        return None

def delete_customer(token, customer_id):
    """Delete a customer via API"""
    try:
        response = requests.delete(
            f"{API_BASE}/customers/{customer_id}",
            headers={
                "Authorization": f"Bearer {token}"
            }
        )
        
        return response.status_code == 200
    except Exception as e:
        print_error(f"Delete error: {e}")
        return False

def verify_audit_log(db, resource_type, resource_id, action, expected_count=1):
    """Verify audit log entry exists"""
    try:
        audit_logs = db.query(AuditTrail).filter(
            AuditTrail.resource_type == resource_type,
            AuditTrail.resource_id == resource_id,
            AuditTrail.action == action
        ).all()
        
        if len(audit_logs) >= expected_count:
            return True, len(audit_logs)
        else:
            return False, len(audit_logs)
    except Exception as e:
        print_error(f"Audit log verification error: {e}")
        return False, 0

def main():
    print_header("Customer CRUD Comprehensive Test")
    print_info("Testing: 25 Create, 25 Update, 5 Delete operations")
    print_info("Verifying: Audit logs for all operations")
    
    # Step 1: Login
    print_header("Step 1: Authentication")
    token = login_and_get_token()
    if not token:
        print_error("Cannot proceed without authentication token")
        sys.exit(1)
    
    # Step 2: Create 25 customers
    print_header("Step 2: Create 25 Customers")
    created_customers = []
    create_success = 0
    create_failed = 0
    
    for i in range(1, 26):
        customer_data = generate_test_customer_data(i)
        print_info(f"Creating customer {i}/25: {customer_data['name']}")
        
        result = create_customer(token, customer_data)
        if result:
            created_customers.append(result)
            create_success += 1
            print_success(f"Created: ID {result.get('id')} - {result.get('name')}")
        else:
            create_failed += 1
            print_error(f"Failed to create customer {i}")
        
        time.sleep(0.1)  # Small delay to avoid rate limiting
    
    print(f"\n{Colors.BOLD}Create Summary:{Colors.RESET}")
    print_success(f"Success: {create_success}/25")
    if create_failed > 0:
        print_error(f"Failed: {create_failed}/25")
    
    if create_success == 0:
        print_error("No customers created. Cannot proceed with updates/deletes.")
        sys.exit(1)
    
    # Step 3: Verify audit logs for creates
    print_header("Step 3: Verify Audit Logs for Creates")
    db = SessionLocal()
    create_audit_verified = 0
    create_audit_failed = 0
    
    for customer in created_customers:
        customer_id = customer.get('id')
        verified, count = verify_audit_log(db, "Customer", customer_id, "CREATE")
        if verified:
            create_audit_verified += 1
            print_success(f"Audit log verified for Customer ID {customer_id} (CREATE)")
        else:
            create_audit_failed += 1
            print_warning(f"Audit log missing or incomplete for Customer ID {customer_id} (found {count}, expected 1)")
    
    print(f"\n{Colors.BOLD}Create Audit Summary:{Colors.RESET}")
    print_success(f"Verified: {create_audit_verified}/{len(created_customers)}")
    if create_audit_failed > 0:
        print_warning(f"Missing: {create_audit_failed}/{len(created_customers)}")
    
    # Step 4: Update 25 customers
    print_header("Step 4: Update 25 Customers")
    update_success = 0
    update_failed = 0
    customers_to_update = created_customers[:25]  # Use first 25
    
    for i, customer in enumerate(customers_to_update, 1):
        customer_id = customer.get('id')
        update_data = {
            "name": f"Updated Customer {i}",
            "city": "Updated City",
            "state": "Updated State",
            "customer_tier": "Premium",
            "contact_person": f"Updated Contact {i}"
        }
        
        print_info(f"Updating customer {i}/25: ID {customer_id}")
        
        result = update_customer(token, customer_id, update_data)
        if result:
            update_success += 1
            print_success(f"Updated: ID {customer_id}")
        else:
            update_failed += 1
            print_error(f"Failed to update customer ID {customer_id}")
        
        time.sleep(0.1)
    
    print(f"\n{Colors.BOLD}Update Summary:{Colors.RESET}")
    print_success(f"Success: {update_success}/25")
    if update_failed > 0:
        print_error(f"Failed: {update_failed}/25")
    
    # Step 5: Verify audit logs for updates
    print_header("Step 5: Verify Audit Logs for Updates")
    update_audit_verified = 0
    update_audit_failed = 0
    
    for customer in customers_to_update:
        customer_id = customer.get('id')
        verified, count = verify_audit_log(db, "Customer", customer_id, "UPDATE")
        if verified:
            update_audit_verified += 1
            print_success(f"Audit log verified for Customer ID {customer_id} (UPDATE)")
        else:
            update_audit_failed += 1
            print_warning(f"Audit log missing for Customer ID {customer_id} (found {count}, expected 1)")
    
    print(f"\n{Colors.BOLD}Update Audit Summary:{Colors.RESET}")
    print_success(f"Verified: {update_audit_verified}/{len(customers_to_update)}")
    if update_audit_failed > 0:
        print_warning(f"Missing: {update_audit_failed}/{len(customers_to_update)}")
    
    # Step 6: Delete 5 customers
    print_header("Step 6: Delete 5 Customers")
    delete_success = 0
    delete_failed = 0
    customers_to_delete = created_customers[:5]  # Delete first 5
    deleted_ids = []
    
    for i, customer in enumerate(customers_to_delete, 1):
        customer_id = customer.get('id')
        deleted_ids.append(customer_id)
        
        print_info(f"Deleting customer {i}/5: ID {customer_id}")
        
        if delete_customer(token, customer_id):
            delete_success += 1
            print_success(f"Deleted: ID {customer_id}")
        else:
            delete_failed += 1
            print_error(f"Failed to delete customer ID {customer_id}")
        
        time.sleep(0.1)
    
    print(f"\n{Colors.BOLD}Delete Summary:{Colors.RESET}")
    print_success(f"Success: {delete_success}/5")
    if delete_failed > 0:
        print_error(f"Failed: {delete_failed}/5")
    
    # Step 7: Verify audit logs for deletes
    print_header("Step 7: Verify Audit Logs for Deletes")
    delete_audit_verified = 0
    delete_audit_failed = 0
    
    for customer_id in deleted_ids:
        verified, count = verify_audit_log(db, "Customer", customer_id, "DELETE")
        if verified:
            delete_audit_verified += 1
            print_success(f"Audit log verified for Customer ID {customer_id} (DELETE)")
        else:
            delete_audit_failed += 1
            print_warning(f"Audit log missing for Customer ID {customer_id} (found {count}, expected 1)")
    
    print(f"\n{Colors.BOLD}Delete Audit Summary:{Colors.RESET}")
    print_success(f"Verified: {delete_audit_verified}/{len(deleted_ids)}")
    if delete_audit_failed > 0:
        print_warning(f"Missing: {delete_audit_failed}/{len(deleted_ids)}")
    
    db.close()
    
    # Final Summary
    print_header("Final Test Summary")
    print(f"{Colors.BOLD}CRUD Operations:{Colors.RESET}")
    print(f"  Create: {Colors.GREEN}{create_success}/25{Colors.RESET}")
    print(f"  Update: {Colors.GREEN}{update_success}/25{Colors.RESET}")
    print(f"  Delete: {Colors.GREEN}{delete_success}/5{Colors.RESET}")
    
    print(f"\n{Colors.BOLD}Audit Log Verification:{Colors.RESET}")
    print(f"  Create Audit: {Colors.GREEN}{create_audit_verified}/{len(created_customers)}{Colors.RESET}")
    print(f"  Update Audit: {Colors.GREEN}{update_audit_verified}/{len(customers_to_update)}{Colors.RESET}")
    print(f"  Delete Audit: {Colors.GREEN}{delete_audit_verified}/{len(deleted_ids)}{Colors.RESET}")
    
    total_operations = create_success + update_success + delete_success
    total_audit_verified = create_audit_verified + update_audit_verified + delete_audit_verified
    total_expected_audit = len(created_customers) + len(customers_to_update) + len(deleted_ids)
    
    print(f"\n{Colors.BOLD}Overall:{Colors.RESET}")
    print(f"  Total Operations: {Colors.BLUE}{total_operations}/55{Colors.RESET}")
    print(f"  Audit Logs Verified: {Colors.BLUE}{total_audit_verified}/{total_expected_audit}{Colors.RESET}")
    
    if total_operations == 55 and total_audit_verified == total_expected_audit:
        print_success("\n🎉 All tests passed successfully!")
        return 0
    else:
        print_warning("\n⚠️  Some tests had issues. Review the output above.")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print_error("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print_error(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

