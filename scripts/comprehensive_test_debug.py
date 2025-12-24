#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Comprehensive Test & Debug Script
Tests backend APIs, frontend pages, and checks for console errors
"""

import sys
import os
import io
import requests
import json
import time
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from urllib.parse import urljoin

# Fix Windows console encoding for emojis
if sys.platform == 'win32':
    try:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
    except:
        pass

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuration
BASE_URL = "http://localhost:8101"  # Local development port
TEST_USER_EMAIL = "admin@example.com"
TEST_USER_PASSWORD = "admin123"

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def print_success(message):
    try:
        print(f"{Colors.GREEN}[OK] {message}{Colors.RESET}")
    except:
        print(f"[OK] {message}")

def print_error(message):
    try:
        print(f"{Colors.RED}[ERROR] {message}{Colors.RESET}")
    except:
        print(f"[ERROR] {message}")

def print_warning(message):
    try:
        print(f"{Colors.YELLOW}[WARN] {message}{Colors.RESET}")
    except:
        print(f"[WARN] {message}")

def print_info(message):
    try:
        print(f"{Colors.BLUE}[INFO] {message}{Colors.RESET}")
    except:
        print(f"[INFO] {message}")

def print_header(message):
    try:
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{message}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*70}{Colors.RESET}\n")
    except:
        print(f"\n{'='*70}")
        print(f"{message}")
        print(f"{'='*70}\n")

def print_section(message):
    try:
        print(f"\n{Colors.BOLD}{Colors.MAGENTA}{'-'*70}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.MAGENTA}{message}{Colors.RESET}")
        print(f"{Colors.BOLD}{Colors.MAGENTA}{'-'*70}{Colors.RESET}\n")
    except:
        print(f"\n{'-'*70}")
        print(f"{message}")
        print(f"{'-'*70}\n")

class TestResults:
    def __init__(self):
        self.total_tests = 0
        self.passed = 0
        self.failed = 0
        self.warnings = 0
        self.errors = []
        self.warnings_list = []
        self.backend_results = {}
        self.frontend_results = {}
        self.console_errors = []
        
    def add_test(self, name: str, passed: bool, error: str = None, warning: str = None):
        self.total_tests += 1
        if passed:
            self.passed += 1
        else:
            self.failed += 1
            if error:
                self.errors.append(f"{name}: {error}")
        if warning:
            self.warnings += 1
            self.warnings_list.append(f"{name}: {warning}")
    
    def get_summary(self) -> Dict:
        return {
            'total': self.total_tests,
            'passed': self.passed,
            'failed': self.failed,
            'warnings': self.warnings,
            'success_rate': (self.passed / self.total_tests * 100) if self.total_tests > 0 else 0
        }

class BackendTester:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
    
    def test_endpoint(self, endpoint: str, method: str = "GET", data: dict = None, 
                     expected_status: int = 200, expected_fields: List[str] = None) -> Tuple[bool, str, dict]:
        """Test an API endpoint"""
        try:
            url = urljoin(self.base_url, endpoint)
            
            if method == "GET":
                response = requests.get(url, headers=self.headers, timeout=10)
            elif method == "POST":
                response = requests.post(url, headers=self.headers, json=data, timeout=10)
            elif method == "PUT":
                response = requests.put(url, headers=self.headers, json=data, timeout=10)
            elif method == "DELETE":
                response = requests.delete(url, headers=self.headers, timeout=10)
            else:
                return False, f"Unsupported method: {method}", {}
            
            # Check status code
            if response.status_code != expected_status:
                return False, f"Expected {expected_status}, got {response.status_code}", {}
            
            # Parse response
            try:
                response_data = response.json()
            except:
                return False, "Invalid JSON response", {}
            
            # Check expected fields
            if expected_fields and isinstance(response_data, dict):
                missing = [f for f in expected_fields if f not in response_data]
                if missing:
                    return True, f"Missing fields: {', '.join(missing)}", response_data
            
            # Check if it's a list
            if isinstance(response_data, list) and len(response_data) > 0:
                # Check first item structure
                if expected_fields:
                    first_item = response_data[0]
                    missing = [f for f in expected_fields if f not in first_item]
                    if missing:
                        return True, f"Missing fields in items: {', '.join(missing)}", response_data
            
            return True, "OK", response_data
            
        except requests.exceptions.Timeout:
            return False, "Request timeout", {}
        except requests.exceptions.ConnectionError:
            return False, "Connection error - Is server running?", {}
        except Exception as e:
            return False, f"Error: {str(e)}", {}
    
    def test_all_endpoints(self, results: TestResults):
        """Test all API endpoints"""
        print_section("Backend API Testing")
        
        endpoints = [
            {
                "endpoint": "/api/subscriptions/",
                "name": "Subscriptions API",
                "expected_fields": ["id", "customer", "product", "status", "amount"]
            },
            {
                "endpoint": "/api/customers/",
                "name": "Customers API",
                "expected_fields": ["id", "name", "email"]
            },
            {
                "endpoint": "/api/products/",
                "name": "Products API",
                "expected_fields": ["id", "name", "price"]
            },
            {
                "endpoint": "/api/users/",
                "name": "Users API",
                "expected_fields": ["id", "email", "role"]
            },
            {
                "endpoint": "/api/subscriptions/reports/summary",
                "name": "Reports Summary API",
                "expected_fields": ["subscriptions", "total_revenue"]
            },
        ]
        
        for endpoint_config in endpoints:
            endpoint = endpoint_config["endpoint"]
            name = endpoint_config["name"]
            expected_fields = endpoint_config.get("expected_fields", [])
            
            print_info(f"Testing {name}...")
            passed, message, data = self.test_endpoint(
                endpoint, 
                expected_fields=expected_fields
            )
            
            if passed:
                if "Missing fields" in message:
                    print_warning(f"{name}: {message}")
                    results.add_test(name, True, warning=message)
                else:
                    print_success(f"{name}: {message}")
                    results.add_test(name, True)
                
                # Store data for analysis
                if isinstance(data, list):
                    results.backend_results[name] = {
                        "count": len(data),
                        "sample": data[0] if data else None
                    }
                else:
                    results.backend_results[name] = data
            else:
                print_error(f"{name}: {message}")
                results.add_test(name, False, error=message)

class FrontendTester:
    def __init__(self, base_url: str, token: str):
        self.base_url = base_url
        self.token = token
    
    def test_page(self, path: str, name: str) -> Tuple[bool, str, List[str]]:
        """Test a frontend page"""
        try:
            url = urljoin(self.base_url, path)
            response = requests.get(url, timeout=10, allow_redirects=False)
            
            if response.status_code in [200, 302]:
                # Check if page contains DataTable references
                content = response.text
                has_datatable_css = 'datatable.css' in content
                has_datatable_js = 'datatable.js' in content
                has_datatable_container = 'DataTable' in content or 'datatable' in content.lower()
                
                issues = []
                if not has_datatable_css:
                    issues.append("Missing datatable.css")
                if not has_datatable_js:
                    issues.append("Missing datatable.js")
                if not has_datatable_container:
                    issues.append("No DataTable container found")
                
                if issues:
                    return True, f"Page loads but: {', '.join(issues)}", issues
                else:
                    return True, "Page loads correctly with DataTable", []
            else:
                return False, f"HTTP {response.status_code}", []
                
        except Exception as e:
            return False, f"Error: {str(e)}", []
    
    def test_all_pages(self, results: TestResults):
        """Test all frontend pages"""
        print_section("Frontend Page Testing")
        
        pages = [
            ("/subscriptions", "Subscriptions Page"),
            ("/customers", "Customers Page"),
            ("/products", "Products Page"),
            ("/users", "Users Page"),
            ("/reports", "Reports Page"),
            ("/admin", "Admin Page"),
            ("/expiry_report", "Expiry Report Page"),
            ("/advanced_reports", "Advanced Reports Page"),
        ]
        
        for path, name in pages:
            print_info(f"Testing {name}...")
            passed, message, issues = self.test_page(path, name)
            
            if passed:
                if issues:
                    print_warning(f"{name}: {message}")
                    results.add_test(name, True, warning=message)
                else:
                    print_success(f"{name}: {message}")
                    results.add_test(name, True)
                results.frontend_results[name] = {"status": "OK", "issues": issues}
            else:
                print_error(f"{name}: {message}")
                results.add_test(name, False, error=message)
                results.frontend_results[name] = {"status": "FAILED", "error": message}

class ConsoleErrorChecker:
    """Check for common console errors"""
    
    @staticmethod
    def check_datatable_errors(results: TestResults):
        """Check for DataTable-specific errors"""
        print_section("DataTable Error Checks")
        
        # Check if DataTable files exist
        datatable_js = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static/js/datatable.js")
        datatable_css = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static/css/datatable.css")
        
        if not os.path.exists(datatable_js):
            print_error("datatable.js file not found")
            results.add_test("DataTable JS File", False, error="File not found")
        else:
            print_success("datatable.js file exists")
            results.add_test("DataTable JS File", True)
        
        if not os.path.exists(datatable_css):
            print_error("datatable.css file not found")
            results.add_test("DataTable CSS File", False, error="File not found")
        else:
            print_success("datatable.css file exists")
            results.add_test("DataTable CSS File", True)
        
        # Check for common issues in datatable.js
        if os.path.exists(datatable_js):
            with open(datatable_js, 'r', encoding='utf-8') as f:
                content = f.read()
                
            issues = []
            if 'class DataTable' not in content:
                issues.append("DataTable class not found")
            if 'window.DataTable' not in content:
                issues.append("Global DataTable not exported")
            
            if issues:
                print_warning(f"DataTable.js issues: {', '.join(issues)}")
                results.add_test("DataTable JS Structure", True, warning=", ".join(issues))
            else:
                print_success("DataTable.js structure looks good")
                results.add_test("DataTable JS Structure", True)
    
    @staticmethod
    def check_template_integration(results: TestResults):
        """Check template integration"""
        print_section("Template Integration Checks")
        
        templates = [
            ("templates/subscriptions.html", "Subscriptions"),
            ("templates/customers.html", "Customers"),
            ("templates/products.html", "Products"),
            ("templates/users.html", "Users"),
            ("templates/reports.html", "Reports"),
            ("templates/admin.html", "Admin"),
            ("templates/expiry_report.html", "Expiry Report"),
            ("templates/advanced_reports.html", "Advanced Reports"),
        ]
        
        for template_path, name in templates:
            full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), template_path)
            
            if not os.path.exists(full_path):
                print_error(f"{name}: Template not found")
                results.add_test(f"{name} Template", False, error="File not found")
                continue
            
            with open(full_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            has_css = 'datatable.css' in content
            has_js = 'datatable.js' in content
            has_init = 'DataTable' in content or 'init' in content.lower()
            
            if has_css and has_js and has_init:
                print_success(f"{name}: Properly integrated")
                results.add_test(f"{name} Template", True)
            else:
                missing = []
                if not has_css: missing.append("CSS")
                if not has_js: missing.append("JS")
                if not has_init: missing.append("Init")
                print_warning(f"{name}: Missing {', '.join(missing)}")
                results.add_test(f"{name} Template", True, warning=f"Missing: {', '.join(missing)}")

class ReportGenerator:
    @staticmethod
    def generate_report(results: TestResults, output_file: str = "test_report.json"):
        """Generate test report"""
        report = {
            "timestamp": datetime.now().isoformat(),
            "summary": results.get_summary(),
            "backend_results": results.backend_results,
            "frontend_results": results.frontend_results,
            "errors": results.errors,
            "warnings": results.warnings_list,
            "console_errors": results.console_errors
        }
        
        report_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), output_file)
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        
        return report_path

def login() -> Optional[str]:
    """Login and get access token"""
    try:
        response = requests.post(
            f"{BASE_URL}/api/auth/login",
            data={
                "username": TEST_USER_EMAIL,
                "password": TEST_USER_PASSWORD
            },
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            return data.get("access_token")
        else:
            print_error(f"Login failed: {response.status_code}")
            print_info("Trying with default credentials...")
            return None
    except requests.exceptions.ConnectionError:
        print_error("Cannot connect to server. Is it running?")
        return None
    except Exception as e:
        print_error(f"Login error: {e}")
        return None

def main():
    print_header("Comprehensive Test & Debug Suite")
    print_info(f"Testing against: {BASE_URL}")
    print_info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    results = TestResults()
    
    # Check server connection
    print_section("Server Connection Check")
    try:
        response = requests.get(BASE_URL, timeout=5)
        print_success("Server is running on port 8101")
    except requests.exceptions.ConnectionError:
        print_error("Server is not running or not accessible")
        print_info("Please start the server: uvicorn app.main:app --reload --port 8101")
        print_info(f"Testing against: {BASE_URL}")
        return 1
    except Exception as e:
        print_error(f"Connection error: {e}")
        return 1
    
    # Login
    print_section("Authentication")
    token = login()
    if not token:
        print_warning("Could not get authentication token. Some tests may fail.")
        print_info("Continuing with limited testing...")
        token = "dummy_token"  # Will fail auth but allow structure checks
    
    # Backend Testing
    if token:
        backend_tester = BackendTester(BASE_URL, token)
        backend_tester.test_all_endpoints(results)
    
    # Frontend Testing
    frontend_tester = FrontendTester(BASE_URL, token if token else "dummy")
    frontend_tester.test_all_pages(results)
    
    # Console Error Checks
    ConsoleErrorChecker.check_datatable_errors(results)
    ConsoleErrorChecker.check_template_integration(results)
    
    # Generate Report
    print_section("Generating Test Report")
    report_path = ReportGenerator.generate_report(results)
    print_success(f"Report saved to: {report_path}")
    
    # Summary
    print_header("Test Summary")
    summary = results.get_summary()
    
    print_info(f"Total Tests: {summary['total']}")
    print_success(f"Passed: {summary['passed']}")
    if summary['failed'] > 0:
        print_error(f"Failed: {summary['failed']}")
    if summary['warnings'] > 0:
        print_warning(f"Warnings: {summary['warnings']}")
    
    print_info(f"Success Rate: {summary['success_rate']:.1f}%")
    
    # Print errors
    if results.errors:
        print_section("Errors Found")
        for error in results.errors:
            print_error(error)
    
    # Print warnings
    if results.warnings_list:
        print_section("Warnings")
        for warning in results.warnings_list:
            print_warning(warning)
    
    # Recommendations
    print_section("Recommendations")
    if summary['failed'] > 0:
        print_warning("Fix failed tests before deployment")
    if summary['warnings'] > 0:
        print_info("Review warnings for potential improvements")
    if summary['success_rate'] == 100:
        print_success("🎉 All tests passed! System is ready.")
    
    return 0 if summary['failed'] == 0 else 1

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

