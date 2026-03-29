#!/usr/bin/env python
"""
Test script for the training model page functionality
"""

import os
import sys
import json
import requests
from pathlib import Path

# Setup Django
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')

import django
django.setup()

# Test configuration
BASE_URL = 'http://127.0.0.1:8000'
USERNAME = 'freshuser'
PASSWORD = 'user123'

# Global session for authenticated requests
session = requests.Session()

def print_test_header(title):
    print(f"\n{'='*60}")
    print(f"🧪 {title}")
    print(f"{'='*60}")

def print_result(test_name, success, message=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} {test_name}")
    if message:
        print(f"   {message}")

def test_server_connectivity():
    """Test if the server is running"""
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        success = response.status_code == 200
        print_result("Server Connectivity", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("Server Connectivity", False, f"Error: {str(e)}")
        return False

def test_authentication():
    """Test user authentication"""
    try:
        # First try to login
        login_data = {
            'username': USERNAME,
            'password': PASSWORD,
            'csrfmiddlewaretoken': 'dummy'  # Will be handled by session
        }

        # Get login page first to get CSRF token
        response = session.get(f"{BASE_URL}/accounts/login/")
        if 'csrfmiddlewaretoken' in response.text:
            # Extract CSRF token (simplified)
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', response.text)
            if csrf_match:
                login_data['csrfmiddlewaretoken'] = csrf_match.group(1)

        response = session.post(f"{BASE_URL}/accounts/login/", data=login_data)

        # Check if login was successful (redirect to dashboard or 200 with success)
        success = response.status_code in [200, 302] and ('dashboard' in response.url or 'Dashboard' in response.text)
        print_result("User Authentication", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_result("User Authentication", False, f"Error: {str(e)}")
        return False

def test_training_page_access():
    """Test if training page loads properly"""
    try:
        response = session.get(f"{BASE_URL}/train/")
        success = response.status_code == 200
        has_form = 'train-form' in response.text
        has_datasets = 'dataset-select' in response.text
        has_models = 'models-list' in response.text

        message = f"Status: {response.status_code}"
        if success:
            message += f", Form: {'✅' if has_form else '❌'}, Datasets: {'✅' if has_datasets else '❌'}, Models: {'✅' if has_models else '❌'}"

        print_result("Training Page Access", success, message)
        return success
    except Exception as e:
        print_result("Training Page Access", False, f"Error: {str(e)}")
        return False

def test_dataset_api():
    """Test dataset loading API"""
    try:
        response = session.get(f"{BASE_URL}/api/datasets/")
        success = response.status_code == 200
        try:
            data = response.json()
            is_list = isinstance(data, list)
            dataset_count = len(data) if is_list else 0
            message = f"Status: {response.status_code}, Datasets: {dataset_count}"
        except:
            message = f"Status: {response.status_code}, Invalid JSON"

        print_result("Dataset API", success, message)
        return success, data if success and 'data' in locals() else []
    except Exception as e:
        print_result("Dataset API", False, f"Error: {str(e)}")
        return False, []

def test_models_api():
    """Test models listing API"""
    try:
        response = session.get(f"{BASE_URL}/api/ml/models/")
        success = response.status_code == 200
        try:
            data = response.json()
            is_list = isinstance(data, list)
            model_count = len(data) if is_list else 0
            message = f"Status: {response.status_code}, Models: {model_count}"
        except:
            message = f"Status: {response.status_code}, Invalid JSON"

        print_result("Models API", success, message)
        return success
    except Exception as e:
        print_result("Models API", False, f"Error: {str(e)}")
        return False

def test_training_workflow(datasets):
    """Test the complete training workflow"""
    if not datasets:
        print_result("Training Workflow", False, "No datasets available")
        return False

    try:
        # Use first available dataset
        dataset = datasets[0]
        dataset_id = dataset.get('id')
        dataset_name = dataset.get('filename', 'Unknown')

        if not dataset_id:
            print_result("Training Workflow", False, "No valid dataset ID")
            return False

        # Prepare training data
        training_data = {
            'dataset_id': str(dataset_id),
            'name': f'test_model_{dataset_name}',
            'population_size': '6',
            'generations': '3',
            'c_range': '1,10',
            'gamma_range': '0.01,0.1'
        }

        # Get CSRF token
        train_page = session.get(f"{BASE_URL}/train/")
        csrf_match = None
        if 'csrfmiddlewaretoken' in train_page.text:
            import re
            csrf_match = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', train_page.text)
            if csrf_match:
                training_data['csrfmiddlewaretoken'] = csrf_match.group(1)

        # Submit training request
        response = session.post(f"{BASE_URL}/api/ml/train/", data=training_data)

        success = response.status_code == 200
        try:
            result = response.json()
            if success and result.get('success'):
                message = f"Training successful! Model ID: {result.get('model_id', 'N/A')}, Accuracy: {result.get('accuracy', 'N/A')}"
            elif 'error' in result:
                message = f"Training failed: {result['error']}"
                success = False
            else:
                message = f"Unexpected response: {result}"
        except:
            message = f"Status: {response.status_code}, Invalid JSON response"

        print_result("Training Workflow", success, message)
        return success
    except Exception as e:
        print_result("Training Workflow", False, f"Error: {str(e)}")
        return False

def run_all_tests():
    """Run all training page tests"""
    print("🚀 Starting Training Model Page Tests")
    print(f"Server: {BASE_URL}")
    print(f"User: {USERNAME}")

    results = []

    # Test 1: Server connectivity
    print_test_header("PHASE 1: Server Connectivity")
    server_ok = test_server_connectivity()
    results.append(("Server Connectivity", server_ok))

    if not server_ok:
        print("\n❌ Cannot proceed without server connectivity")
        return results

    # Test 2: Authentication
    print_test_header("PHASE 2: Authentication")
    auth_ok = test_authentication()
    results.append(("Authentication", auth_ok))

    if not auth_ok:
        print("\n❌ Cannot proceed without authentication")
        return results

    # Test 3: Training page access
    print_test_header("PHASE 3: Page Access")
    page_ok = test_training_page_access()
    results.append(("Page Access", page_ok))

    # Test 4: Dataset API
    print_test_header("PHASE 4: Data APIs")
    datasets_ok, datasets = test_dataset_api()
    results.append(("Dataset API", datasets_ok))

    models_ok = test_models_api()
    results.append(("Models API", models_ok))

    # Test 5: Training workflow
    if datasets_ok and datasets:
        print_test_header("PHASE 5: Training Workflow")
        training_ok = test_training_workflow(datasets)
        results.append(("Training Workflow", training_ok))
    else:
        print_test_header("PHASE 5: Training Workflow")
        print_result("Training Workflow", False, "Skipped - no datasets available")
        results.append(("Training Workflow", False))

    # Summary
    print_test_header("TEST SUMMARY")
    passed = sum(1 for _, success in results if success)
    total = len(results)

    print(f"Tests Passed: {passed}/{total}")

    for test_name, success in results:
        status = "✅" if success else "❌"
        print(f"  {status} {test_name}")

    overall_success = passed == total
    print(f"\n{'🎉 ALL TESTS PASSED!' if overall_success else '⚠️  Some tests failed'}")

    return results

if __name__ == "__main__":
    try:
        results = run_all_tests()
    except KeyboardInterrupt:
        print("\n\n⏹️  Tests interrupted by user")
    except Exception as e:
        print(f"\n💥 Test execution failed: {e}")
        import traceback
        traceback.print_exc()
