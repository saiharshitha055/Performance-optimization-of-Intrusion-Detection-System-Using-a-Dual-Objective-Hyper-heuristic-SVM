#!/usr/bin/env python
"""
Simple test for admin dashboard UI functionality
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model

def test_admin_dashboard_ui():
    """Test admin dashboard UI loading and basic functionality"""
    print("Testing Admin Dashboard UI...")

    client = Client()

    # Try to login with the provided admin user
    admin_user = get_user_model().objects.filter(username='freshadmin').first()
    if admin_user and admin_user.is_active:
        test_password = 'admin123'
    else:
        # Fallback to existing admin user
        admin_users = get_user_model().objects.filter(role='admin', is_active=True)
        if not admin_users.exists():
            print("❌ No active admin users found")
            return False
        admin_user = admin_users.first()
        test_password = 'admin123'  # Try common passwords

    print(f"Using admin user: {admin_user.username}")

    # Try login with known password
    login_success = client.login(username=admin_user.username, password=test_password)
    if login_success:
        print(f"✅ Admin login successful with password: {test_password}")
    else:
        print("❌ Could not login as admin")
        return False

    # Test admin dashboard page
    response = client.get('/admin-dashboard/')
    if response.status_code != 200:
        print(f"❌ Admin dashboard page failed: Status {response.status_code}")
        return False

    print("✅ Admin dashboard page loads successfully")

    # Check if the new sections are in the HTML
    content = response.content.decode('utf-8')
    required_sections = [
        'admin-dataset-list',
        'admin-model-list',
        'admin-all-detections',
        'loadAdminDatasets',
        'loadAdminModels',
        'loadAdminDetections'
    ]

    missing_sections = []
    for section in required_sections:
        if section not in content:
            missing_sections.append(section)

    if missing_sections:
        print(f"❌ Missing sections in HTML: {missing_sections}")
        return False

    print("✅ All required sections found in admin dashboard HTML")

    # Test API endpoints that the dashboard uses
    api_tests = [
        ('/api/dashboard/stats/', 'Dashboard Stats'),
        ('/api/datasets/', 'Datasets API'),
        ('/api/ml/models/', 'ML Models API'),
        ('/api/ml/detections/', 'Detections API'),
        ('/api/users/list/', 'Users List API'),
    ]

    api_failures = []
    for endpoint, name in api_tests:
        response = client.get(endpoint)
        if response.status_code != 200:
            api_failures.append(f"{name} ({response.status_code})")
        else:
            print(f"✅ {name} API accessible")

    if api_failures:
        print(f"❌ API failures: {api_failures}")
        return False

    print("✅ All admin dashboard APIs working")
    print("🎉 Admin dashboard UI testing completed successfully!")
    return True

if __name__ == "__main__":
    success = test_admin_dashboard_ui()
    sys.exit(0 if success else 1)
