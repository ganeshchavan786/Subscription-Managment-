#!/usr/bin/env python3
"""
DataTable Implementation Test Script
Tests all pages with DataTable framework to ensure they work correctly
"""

import sys
import os
import requests
import json
from datetime import datetime

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuration
BASE_URL = "http://localhost:8009"
TEST_USER_EMAIL = "admin@example.com"
TEST_USER_PASSWORD = "admin123"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.RESET}")

def print_error(message):
    print(f"{Colors.RED}❌ {message}{Colors.RESET}")

def print_warning(message):
    print(f"{Colors.YELLOW}⚠️  {message}{Colors.RESET}")

def print_info(message):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.RESET}")

def print_header(message):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{message}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}\n")

def login():
    """Login and get access token"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": TEST_USER_EMAIL,
                "password": TEST_USER_PASSWORD
            }
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")
        else:
            print_error(f"Login failed: {response.status_code}")
            return None
    except Exception as e:
        print_error(f"Login error: {e}")
        return None

def test_page_endpoint(token, endpoint, page_name):
    """Test if a page endpoint is accessible"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers, allow_redirects=False)
        
        if response.status_code in [200, 302]:  # 302 is redirect (OK for pages)
            print_success(f"{page_name}: Page accessible")
            return True
        else:
            print_error(f"{page_name}: Page returned {response.status_code}")
            return False
    except Exception as e:
        print_error(f"{page_name}: Error - {e}")
        return False

def test_api_endpoint(token, endpoint, page_name, expected_fields=None):
    """Test if an API endpoint returns data in correct format"""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}{endpoint}", headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            
            # Check if data is a list
            if isinstance(data, list):
                if len(data) > 0:
                    print_success(f"{page_name}: API returns {len(data)} items")
                    
                    # Check expected fields if provided
                    if expected_fields:
                        first_item = data[0]
                        missing_fields = [f for f in expected_fields if f not in first_item]
                        if missing_fields:
                            print_warning(f"{page_name}: Missing fields: {', '.join(missing_fields)}")
                        else:
                            print_success(f"{page_name}: All expected fields present")
                    
                    return True
                else:
                    print_warning(f"{page_name}: API returns empty list (OK if no data)")
                    return True
            else:
                print_warning(f"{page_name}: API returns non-list data: {type(data)}")
                return True
        else:
            print_error(f"{page_name}: API returned {response.status_code}")
            return False
    except Exception as e:
        print_error(f"{page_name}: API error - {e}")
        return False

def test_datatable_files():
    """Test if DataTable framework files exist"""
    print_header("Testing DataTable Framework Files")
    
    files_to_check = [
        ("static/js/datatable.js", "DataTable JavaScript"),
        ("static/css/datatable.css", "DataTable CSS"),
    ]
    
    all_exist = True
    for file_path, name in files_to_check:
        full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), file_path)
        if os.path.exists(full_path):
            print_success(f"{name}: File exists")
        else:
            print_error(f"{name}: File not found at {full_path}")
            all_exist = False
    
    return all_exist

def test_html_templates():
    """Test if HTML templates include DataTable"""
    print_header("Testing HTML Templates")
    
    templates_to_check = [
        ("templates/subscriptions.html", "Subscriptions"),
        ("templates/customers.html", "Customers"),
        ("templates/products.html", "Products"),
        ("templates/users.html", "Users"),
        ("templates/reports.html", "Reports"),
    ]
    
    results = {}
    for template_path, name in templates_to_check:
        full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), template_path)
        if os.path.exists(full_path):
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            has_css = 'datatable.css' in content
            has_js = 'datatable.js' in content
            has_container = 'DataTable' in content or 'DataTable' in content
            
            if has_css and has_js and has_container:
                print_success(f"{name}: DataTable integrated")
                results[name] = True
            else:
                missing = []
                if not has_css: missing.append("CSS")
                if not has_js: missing.append("JS")
                if not has_container: missing.append("Container")
                print_warning(f"{name}: Missing {', '.join(missing)}")
                results[name] = False
        else:
            print_error(f"{name}: Template not found")
            results[name] = False
    
    return results

def main():
    print_header("DataTable Implementation Test Suite")
    print_info(f"Testing against: {BASE_URL}")
    print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # Test 1: Framework files
    files_ok = test_datatable_files()
    
    # Test 2: HTML templates
    templates_ok = test_html_templates()
    
    # Test 3: Login
    print_header("Testing Authentication")
    token = login()
    if not token:
        print_error("Cannot proceed without authentication token")
        return
    
    print_success("Authentication successful")
    
    # Test 4: API endpoints
    print_header("Testing API Endpoints")
    
    api_tests = [
        ("/api/subscriptions/", "Subscriptions API", ["id", "customer", "product", "status"]),
        ("/api/customers/", "Customers API", ["id", "name", "email"]),
        ("/api/products/", "Products API", ["id", "name", "price"]),
        ("/api/users/", "Users API", ["id", "email", "role"]),
        ("/api/subscriptions/reports/summary", "Reports API", ["subscriptions"]),
    ]
    
    api_results = {}
    for endpoint, name, expected_fields in api_tests:
        api_results[name] = test_api_endpoint(token, endpoint, name, expected_fields)
    
    # Test 5: Page endpoints
    print_header("Testing Page Endpoints")
    
    page_tests = [
        ("/subscriptions", "Subscriptions Page"),
        ("/customers", "Customers Page"),
        ("/products", "Products Page"),
        ("/users", "Users Page"),
        ("/reports", "Reports Page"),
    ]
    
    page_results = {}
    for endpoint, name in page_tests:
        page_results[name] = test_page_endpoint(token, endpoint, name)
    
    # Summary
    print_header("Test Summary")
    
    total_tests = 0
    passed_tests = 0
    
    # Framework files
    if files_ok:
        passed_tests += 1
    total_tests += 1
    
    # Templates
    template_passed = sum(1 for v in templates_ok.values() if v)
    template_total = len(templates_ok)
    passed_tests += template_passed
    total_tests += template_total
    
    # API endpoints
    api_passed = sum(1 for v in api_results.values() if v)
    api_total = len(api_results)
    passed_tests += api_passed
    total_tests += api_total
    
    # Page endpoints
    page_passed = sum(1 for v in page_results.values() if v)
    page_total = len(page_results)
    passed_tests += page_passed
    total_tests += page_total
    
    print_info(f"Total Tests: {total_tests}")
    print_info(f"Passed: {passed_tests}")
    print_info(f"Failed: {total_tests - passed_tests}")
    
    if passed_tests == total_tests:
        print_success("\n🎉 All tests passed!")
        return 0
    else:
        print_warning(f"\n⚠️  {total_tests - passed_tests} test(s) failed")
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

