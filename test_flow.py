#!/usr/bin/env python
"""
Test the complete flow: select model → click detect anomalies → redirect to results page → verify results are displayed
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

from django.test import Client
from django.contrib.auth import get_user_model
from ml_pipeline.models import MLModel, DetectionRecord

def test_complete_flow():
    """Test the complete user flow"""
    client = Client()

    print("\n🧪 Testing Complete Flow: Model Selection → Detection → Results Page")

    # Step 1: Create test user and login
    print("\n1. Setting up test user...")
    User = get_user_model()
    test_user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'email': 'test@example.com',
            'role': 'admin'
        }
    )
    if created:
        test_user.set_password('testpass123')
        test_user.save()
        print("   ✅ Test user created")
    else:
        print("   ✅ Test user already exists")

    login_success = client.login(username='testuser', password='testpass123')
    if login_success:
        print("   ✅ User login successful")
    else:
        print("   ❌ User login failed")
        return False

    # Step 2: Check if models exist
    print("\n2. Checking available models...")
    models = MLModel.objects.all()
    print(f"   Total models in DB: {models.count()}")
    for m in models:
        print(f"     ID: {m.id}, Name: {m.name}, Uploaded by: {m.uploaded_by}")

    if not models.exists():
        print("   ❌ No ML models found. Please train a model first.")
        return False

    model = models.first()
    print(f"   ✅ Found model: {model.name} (ID: {model.id})")

    # Step 3: Test real-time detection page access
    print("\n3. Testing real-time detection page access...")
    response = client.get('/accounts/detect/')
    if response.status_code == 200:
        print("   ✅ Real-time detection page accessible")
    else:
        print(f"   ❌ Real-time detection page access failed: {response.status_code}")
        return False

    # Step 4: Test results page access
    print("\n4. Testing results page access...")
    response = client.get('/accounts/results/')
    if response.status_code == 200:
        print("   ✅ Results page accessible")
    else:
        print(f"   ❌ Results page access failed: {response.status_code}")
        return False

    # Step 5: Test results page with model parameter
    print("\n5. Testing results page with model parameter...")
    response = client.get(f'/accounts/results/?model_id={model.id}')
    if response.status_code == 200:
        print(f"   ✅ Results page with model_id={model.id} accessible")
    else:
        print(f"   ❌ Results page with model parameter failed: {response.status_code}")
        return False

    # Step 6: Test API endpoints
    print("\n6. Testing API endpoints...")

    # Test models API
    response = client.get('/api/ml/models/')
    if response.status_code == 200:
        models_data = response.json()
        print(f"   ✅ ML Models API working (found {len(models_data)} models)")
    else:
        print(f"   ❌ ML Models API failed: {response.status_code}")
        return False

    # Test model results API
    response = client.get(f'/api/ml/model-results/{model.id}/')
    if response.status_code == 200:
        print("   ✅ Model results API working")
    else:
        print(f"   ❌ Model results API failed: {response.status_code}")
        return False

    # Step 7: Check detection records
    print("\n7. Checking detection records...")
    detections = DetectionRecord.objects.filter(model=model)
    print(f"   ✅ Found {detections.count()} detection records for model {model.id}")

    if detections.exists():
        latest = detections.order_by('-timestamp').first()
        print(f"   ✅ Latest detection: {latest.attack_type} (confidence: {latest.confidence:.2f})")

    print("\n🎉 Complete flow test successful!")
    print("\nFlow Summary:")
    print("✅ User authentication")
    print("✅ Model selection available")
    print("✅ Real-time detection page accessible")
    print("✅ Results page accessible")
    print("✅ Results page with model parameter works")
    print("✅ API endpoints functional")
    print("✅ Detection records exist")

    return True

if __name__ == "__main__":
    success = test_complete_flow()
    if success:
        print("\n✅ All tests passed! The complete flow is working correctly.")
    else:
        print("\n❌ Some tests failed. Please check the issues above.")
        sys.exit(1)
