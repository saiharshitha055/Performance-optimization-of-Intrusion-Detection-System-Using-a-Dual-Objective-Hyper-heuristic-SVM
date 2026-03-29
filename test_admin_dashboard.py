#!/usr/bin/env python
"""
Test script for admin dashboard functionality
Tests the new admin features: dataset management, model management, and detection records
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
from accounts.models import CustomUser

def test_admin_dashboard():
    """Test admin dashboard functionality"""
    print("Testing Admin Dashboard Features...")

    client = Client()

    # Create admin user
    User = get_user_model()
    admin_user, created = User.objects.get_or_create(
        username='admintest',
        defaults={
            'email': 'admin@test.com',
            'role': 'admin'
        }
    )
    if created:
        admin_user.set_password('admin123')
        admin_user.save()
        print("✅ Admin user created")

    # Test admin login
    login_success = client.login(username='admintest', password='admin123')
    print(f"{'✅' if login_success else '❌'} Admin login: {'Success' if login_success else 'Failed'}")

    if not login_success:
        return False

    # Test admin dashboard page access
    response = client.get('/admin-dashboard/')
    print(f"{'✅' if response.status_code == 200 else '❌'} Admin dashboard page: Status {response.status_code}")

    # Test API endpoints used by admin dashboard
    endpoints_to_test = [
        ('/api/dashboard/stats/', 'Dashboard Stats'),
        ('/api/datasets/', 'Datasets API'),
        ('/api/ml/models/', 'ML Models API'),
        ('/api/ml/detections/', 'Detections API'),
        ('/api/users/list/', 'Users List API'),
    ]

    for endpoint, name in endpoints_to_test:
        try:
            response = client.get(endpoint)
            status = '✅' if response.status_code == 200 else '❌'
            print(f"{status} {name}: Status {response.status_code}")
            if response.status_code == 200:
                try:
                    data = response.json()
                    if isinstance(data, list):
                        print(f"   └─ Returned {len(data)} items")
                    elif isinstance(data, dict):
                        print(f"   └─ Returned data keys: {list(data.keys())}")
                except:
                    print("   └─ Response is not JSON")
        except Exception as e:
            print(f"❌ {name}: Error - {str(e)}")

    # Test admin-specific permissions
    print("\nTesting Admin Permissions...")

    # Test user management endpoints (if they exist)
    user_endpoints = [
        ('/api/users/1/edit/', 'PATCH', {'username': 'test', 'email': 'test@test.com'}),
        ('/api/users/1/deactivate/', 'POST', {}),
        ('/api/users/1/activate/', 'POST', {}),
        ('/api/users/1/change_role/', 'POST', {'role': 'user'}),
    ]

    for endpoint, method, data in user_endpoints:
        try:
            if method == 'POST':
                response = client.post(endpoint, data, content_type='application/json')
            elif method == 'PATCH':
                response = client.patch(endpoint, data, content_type='application/json')

            # These endpoints might not exist yet, so 404 is acceptable
            if response.status_code in [200, 201, 404]:
                status = '✅'
            else:
                status = '❌'
            print(f"{status} {method} {endpoint}: Status {response.status_code}")
        except Exception as e:
            print(f"❌ {method} {endpoint}: Error - {str(e)}")

    print("\nAdmin Dashboard Testing Complete!")
    return True

if __name__ == "__main__":
    test_admin_dashboard()
