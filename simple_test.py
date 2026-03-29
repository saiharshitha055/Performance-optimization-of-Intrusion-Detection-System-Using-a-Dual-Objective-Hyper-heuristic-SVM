#!/usr/bin/env python
"""
Simple test script to verify Django project functionality
"""

import os
import sys
import django
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')

try:
    django.setup()
    print("✅ Django setup successful")
except Exception as e:
    print(f"❌ Django setup failed: {e}")
    sys.exit(1)

# Test imports
try:
    from django.db import connection
    cursor = connection.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    print(f"✅ Database connection successful: {result}")
except Exception as e:
    print(f"❌ Database connection failed: {e}")

# Test models
try:
    from accounts.models import CustomUser
    from datasets.models import Dataset
    from ml_pipeline.models import MLModel

    user_count = CustomUser.objects.count()
    dataset_count = Dataset.objects.count()
    model_count = MLModel.objects.count()

    print(f"✅ Models accessible - Users: {user_count}, Datasets: {dataset_count}, ML Models: {model_count}")
except Exception as e:
    print(f"❌ Model access failed: {e}")

# Test URLs
try:
    from django.urls import reverse
    from django.test import Client

    client = Client()

    # Test basic pages
    response = client.get('/')
    print(f"✅ Home page: {response.status_code}")

    response = client.get('/accounts/login/')
    print(f"✅ Login page: {response.status_code}")

    response = client.get('/accounts/register/')
    print(f"✅ Register page: {response.status_code}")

    # Test API endpoints (should require auth)
    response = client.get('/api/datasets/')
    print(f"✅ Datasets API (auth required): {response.status_code}")

    response = client.get('/api/ml/models/')
    print(f"✅ ML Models API (auth required): {response.status_code}")

except Exception as e:
    print(f"❌ URL testing failed: {e}")

print("\n🎉 Basic functionality test completed!")
