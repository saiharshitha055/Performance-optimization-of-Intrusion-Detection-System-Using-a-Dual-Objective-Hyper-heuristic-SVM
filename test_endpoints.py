#!/usr/bin/env python
"""
Comprehensive API Testing Script for Cybersecurity Django Project
Tests all endpoints, authentication, and core functionality
"""

import requests
import json
import os
import sys
from pathlib import Path

# Add project directory to path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')
import django
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model
from accounts.models import CustomUser

# Test configuration
BASE_URL = 'http://127.0.0.1:8000'
TEST_RESULTS = []

def log_test_result(test_name, status, message, details=None):
    """Log test results"""
    result = {
        'test': test_name,
        'status': 'PASS' if status else 'FAIL',
        'message': message,
        'details': details
    }
    TEST_RESULTS.append(result)
    print(f"{'✅' if status else '❌'} {test_name}: {message}")
    if details:
        print(f"   Details: {details}")

def test_server_connectivity():
    """Test basic server connectivity"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=10)
        log_test_result(
            "Server Connectivity",
            response.status_code == 200,
            f"Server responded with status {response.status_code}",
            f"Response time: {response.elapsed.total_seconds()}s"
        )
        return response.status_code == 200
    except Exception as e:
        log_test_result("Server Connectivity", False, f"Server connection failed: {str(e)}")
        return False

def test_authentication_endpoints():
    """Test authentication-related endpoints"""
    client = Client()

    # Test login page access
    try:
        response = client.get('/accounts/login/')
        log_test_result(
            "Login Page Access",
            response.status_code == 200,
            "Login page accessible",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("Login Page Access", False, f"Login page error: {str(e)}")

    # Test registration page access
    try:
        response = client.get('/accounts/register/')
        log_test_result(
            "Registration Page Access",
            response.status_code == 200,
            "Registration page accessible",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("Registration Page Access", False, f"Registration page error: {str(e)}")

def test_api_endpoints_without_auth():
    """Test API endpoints that don't require authentication"""
    client = Client()

    # Test ML models list (should require auth)
    try:
        response = client.get('/api/ml/models/')
        log_test_result(
            "ML Models API (No Auth)",
            response.status_code == 401 or response.status_code == 403,
            "Correctly requires authentication",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("ML Models API (No Auth)", False, f"API error: {str(e)}")

    # Test datasets API (should require auth)
    try:
        response = client.get('/api/datasets/')
        log_test_result(
            "Datasets API (No Auth)",
            response.status_code == 401 or response.status_code == 403,
            "Correctly requires authentication",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("Datasets API (No Auth)", False, f"API error: {str(e)}")

def test_user_creation_and_auth():
    """Test user creation and authentication"""
    client = Client()

    # Create test user
    try:
        # Check if test user exists, create if not
        User = get_user_model()
        test_user, created = User.objects.get_or_create(
            username='testuser',
            defaults={
                'email': 'test@example.com',
                'role': 'user'
            }
        )
        if created:
            test_user.set_password('testpass123')
            test_user.save()
            log_test_result("Test User Creation", True, "Test user created successfully")
        else:
            log_test_result("Test User Creation", True, "Test user already exists")

        # Test login
        login_success = client.login(username='testuser', password='testpass123')
        log_test_result(
            "User Authentication",
            login_success,
            "User login successful" if login_success else "User login failed"
        )

        return login_success, client

    except Exception as e:
        log_test_result("User Creation/Auth", False, f"User creation/auth error: {str(e)}")
        return False, None

def test_authenticated_endpoints(client):
    """Test endpoints that require authentication"""
    if not client:
        log_test_result("Authenticated Endpoints", False, "No authenticated client available")
        return

    # Test datasets API with auth
    try:
        response = client.get('/api/datasets/')
        log_test_result(
            "Datasets API (Authenticated)",
            response.status_code == 200,
            "Datasets API accessible with auth",
            f"Status: {response.status_code}, Items: {len(response.json()) if response.content else 0}"
        )
    except Exception as e:
        log_test_result("Datasets API (Authenticated)", False, f"API error: {str(e)}")

    # Test ML models API with auth
    try:
        response = client.get('/api/ml/models/')
        log_test_result(
            "ML Models API (Authenticated)",
            response.status_code == 200,
            "ML Models API accessible with auth",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("ML Models API (Authenticated)", False, f"API error: {str(e)}")

def test_admin_functionality():
    """Test admin functionality"""
    client = Client()

    # Create admin user if not exists
    try:
        User = get_user_model()
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'role': 'admin'
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()

        # Test admin login
        admin_login = client.login(username='admin', password='admin123')
        log_test_result(
            "Admin Authentication",
            admin_login,
            "Admin login successful" if admin_login else "Admin login failed"
        )

        if admin_login:
            # Test admin dashboard access
            try:
                response = client.get('/admin/')
                log_test_result(
                    "Admin Dashboard Access",
                    response.status_code == 200,
                    "Admin dashboard accessible",
                    f"Status: {response.status_code}"
                )
            except Exception as e:
                log_test_result("Admin Dashboard Access", False, f"Admin dashboard error: {str(e)}")

    except Exception as e:
        log_test_result("Admin Functionality", False, f"Admin setup error: {str(e)}")

def test_static_files():
    """Test static file serving"""
    try:
        response = requests.get(f"{BASE_URL}/static/", timeout=10)
        # Static files might return 404 for directory listing, which is normal
        log_test_result(
            "Static Files",
            response.status_code in [200, 403, 404],
            "Static files endpoint responding",
            f"Status: {response.status_code}"
        )
    except Exception as e:
        log_test_result("Static Files", False, f"Static files error: {str(e)}")

def test_database_operations():
    """Test basic database operations"""
    try:
        from datasets.models import Dataset
        from ml_pipeline.models import MLModel

        # Test dataset count
        dataset_count = Dataset.objects.count()
        log_test_result(
            "Database - Datasets",
            True,
            f"Dataset model accessible, count: {dataset_count}"
        )

        # Test ML model count
        model_count = MLModel.objects.count()
        log_test_result(
            "Database - ML Models",
            True,
            f"MLModel accessible, count: {model_count}"
        )

    except Exception as e:
        log_test_result("Database Operations", False, f"Database error: {str(e)}")

def generate_report():
    """Generate comprehensive test report"""
    print("\n" + "="*60)
    print("COMPREHENSIVE TESTING REPORT")
    print("="*60)

    passed = sum(1 for r in TEST_RESULTS if r['status'] == 'PASS')
    failed = sum(1 for r in TEST_RESULTS if r['status'] == 'FAIL')
    total = len(TEST_RESULTS)

    print(f"\nTest Summary: {passed}/{total} tests passed ({failed} failed)")

    if failed > 0:
        print("\n❌ FAILED TESTS:")
        for result in TEST_RESULTS:
            if result['status'] == 'FAIL':
                print(f"  - {result['test']}: {result['message']}")

    print("\n✅ PASSED TESTS:")
    for result in TEST_RESULTS:
        if result['status'] == 'PASS':
            print(f"  - {result['test']}: {result['message']}")

    print("\n" + "="*60)

    return passed, failed, total

def main():
    """Run all tests"""
    print("Starting comprehensive API and functionality testing...")

    # Basic connectivity
    if not test_server_connectivity():
        print("❌ Server not accessible. Aborting tests.")
        return

    # Authentication tests
    test_authentication_endpoints()

    # API tests without auth
    test_api_endpoints_without_auth()

    # User creation and auth
    auth_success, authenticated_client = test_user_creation_and_auth()

    # Authenticated endpoint tests
    if auth_success and authenticated_client:
        test_authenticated_endpoints(authenticated_client)

    # Admin functionality
    test_admin_functionality()

    # Static files
    test_static_files()

    # Database operations
    test_database_operations()

    # Generate report
    passed, failed, total = generate_report()

    if failed == 0:
        print("🎉 All tests passed! Your Django application is working correctly.")
    else:
        print(f"⚠️  {failed} test(s) failed. Please review the issues above.")

if __name__ == "__main__":
    main()
