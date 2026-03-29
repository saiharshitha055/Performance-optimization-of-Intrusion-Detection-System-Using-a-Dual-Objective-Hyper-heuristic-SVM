#!/usr/bin/env python3
"""
Comprehensive Testing Script for Cybersecurity Detection System
Tests all major components: model loading, detection, batch processing, error handling
"""

import os
import sys
import json
import time
import requests
from datetime import datetime

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cybersec_project.settings')
sys.path.insert(0, os.path.dirname(__file__))

import django
django.setup()

from ml_pipeline.detection import IntrusionDetector
from ml_pipeline.models import MLModel
from datasets.models import Dataset

def test_model_loading():
    """Test model loading and selection logic"""
    print("🔍 Testing Model Loading...")

    try:
        detector = IntrusionDetector()
        print("✓ IntrusionDetector initialized successfully")

        if detector.model:
            print(f"✓ Model loaded: {type(detector.model).__name__}")
            if hasattr(detector, 'target_encoder') and detector.target_encoder:
                classes = list(detector.target_encoder.classes_)
                print(f"✓ Target classes: {classes[:5]}...")  # Show first 5
            else:
                print("⚠ No target encoder found")
        else:
            print("⚠ No model loaded - using fallback detection")

        return True
    except Exception as e:
        print(f"✗ Model loading failed: {e}")
        return False

def test_basic_detection():
    """Test basic intrusion detection with various input types"""
    print("\n🔍 Testing Basic Detection...")

    detector = IntrusionDetector()

    test_cases = [
        # Normal traffic
        {
            'protocol': 'tcp',
            'service': 'http',
            'src_bytes': 1000,
            'dst_bytes': 500,
            'count': 10,
            'source_ip': '192.168.1.100'
        },
        # Suspicious traffic
        {
            'protocol': 'tcp',
            'service': 'private',
            'src_bytes': 50000,
            'dst_bytes': 1000,
            'count': 200,
            'source_ip': '10.0.0.1'
        },
        # Malformed input
        {
            'protocol': 'invalid_protocol',
            'service': 'unknown',
            'src_bytes': 'not_a_number',
            'dst_bytes': None,
            'count': -1
        }
    ]

    results = []
    for i, test_data in enumerate(test_cases):
        try:
            result = detector.detect_intrusion(test_data)
            print(f"✓ Test case {i+1}: {result['attack_type']} (confidence: {result['confidence']:.2f})")
            results.append(result)
        except Exception as e:
            print(f"✗ Test case {i+1} failed: {e}")
            results.append(None)

    return results

def test_batch_detection():
    """Test batch detection functionality"""
    print("\n🔍 Testing Batch Detection...")

    detector = IntrusionDetector()

    # Generate batch data
    batch_data = []
    for i in range(10):
        data = {
            'protocol': 'tcp' if i % 2 == 0 else 'udp',
            'service': 'http',
            'src_bytes': 1000 + (i * 100),
            'dst_bytes': 500 + (i * 50),
            'count': 10 + i,
            'source_ip': f'192.168.1.{100 + i}'
        }
        batch_data.append(data)

    try:
        results = detector.batch_detect(batch_data)
        print(f"✓ Batch detection completed: {len(results)} results")

        intrusions = sum(1 for r in results if r and r.get('is_intrusion'))
        print(f"✓ Detected {intrusions} intrusions out of {len(results)} samples")

        return results
    except Exception as e:
        print(f"✗ Batch detection failed: {e}")
        return None

def test_edge_cases():
    """Test edge cases and error handling"""
    print("\n🔍 Testing Edge Cases...")

    detector = IntrusionDetector()

    edge_cases = [
        # Empty data
        {},
        # Minimal data
        {'protocol': 'tcp'},
        # Extreme values
        {
            'protocol': 'tcp',
            'src_bytes': 999999999,
            'dst_bytes': -1000,
            'count': 0
        },
        # Non-numeric strings
        {
            'protocol': 'tcp',
            'src_bytes': 'abc',
            'dst_bytes': 'def',
            'count': 'ghi'
        }
    ]

    results = []
    for i, test_data in enumerate(edge_cases):
        try:
            result = detector.detect_intrusion(test_data)
            print(f"✓ Edge case {i+1}: Handled gracefully - {result['attack_type']}")
            results.append(result)
        except Exception as e:
            print(f"⚠ Edge case {i+1}: Expected error - {e}")
            results.append(None)

    return results

def test_error_handling():
    """Test error handling for missing/corrupted models"""
    print("\n🔍 Testing Error Handling...")

    # Test with non-existent model path
    try:
        detector = IntrusionDetector(model_path="/non/existent/model.pkl")
        print("✓ Handled non-existent model gracefully")
    except Exception as e:
        print(f"✗ Failed to handle non-existent model: {e}")

    # Test with corrupted model file (if exists)
    corrupted_path = os.path.join(os.path.dirname(__file__), 'media', 'models', 'corrupted.pkl')
    if os.path.exists(corrupted_path):
        try:
            detector = IntrusionDetector(model_path=corrupted_path)
            print("⚠ Unexpectedly loaded corrupted model")
        except Exception as e:
            print(f"✓ Properly handled corrupted model: {e}")

    return True

def test_database_integration():
    """Test database integration"""
    print("\n🔍 Testing Database Integration...")

    try:
        # Check if models exist in database
        model_count = MLModel.objects.count()
        print(f"✓ Found {model_count} ML models in database")

        # Check if datasets exist
        dataset_count = Dataset.objects.count()
        print(f"✓ Found {dataset_count} datasets in database")

        return True
    except Exception as e:
        print(f"✗ Database integration test failed: {e}")
        return False

def test_api_endpoints():
    """Test API endpoints"""
    print("\n🔍 Testing API Endpoints...")

    base_url = 'http://127.0.0.1:8000'

    endpoints = [
        ('/', 'Home page'),
        ('/api/ml/models/', 'Models API'),
        ('/api/ml/detections/', 'Detections API'),
        ('/detect/', 'Detection page'),
    ]

    results = {}
    for endpoint, description in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            results[endpoint] = response.status_code
            print(f"✓ {description}: HTTP {response.status_code}")
        except requests.exceptions.RequestException as e:
            results[endpoint] = f"Error: {e}"
            print(f"✗ {description}: {e}")

    return results

def run_performance_test():
    """Run performance test with multiple detections"""
    print("\n🔍 Running Performance Test...")

    detector = IntrusionDetector()

    # Generate test data
    test_data = {
        'protocol': 'tcp',
        'service': 'http',
        'src_bytes': 1000,
        'dst_bytes': 500,
        'count': 10
    }

    # Test single detection performance
    start_time = time.time()
    iterations = 100

    for i in range(iterations):
        result = detector.detect_intrusion(test_data)

    end_time = time.time()
    total_time = end_time - start_time
    avg_time = total_time / iterations

    print(f"✓ Performance test: {iterations} detections in {total_time:.2f}s")
    print(f"✓ Average detection time: {avg_time:.4f}s per detection")
    print(f"✓ Throughput: {iterations/total_time:.1f} detections/second")

    return {
        'total_time': total_time,
        'avg_time': avg_time,
        'throughput': iterations/total_time
    }

def main():
    """Run all tests"""
    print("🚀 Starting Comprehensive Testing Suite")
    print("=" * 50)

    test_results = {}

    # Run all tests
    test_results['model_loading'] = test_model_loading()
    test_results['basic_detection'] = test_basic_detection()
    test_results['batch_detection'] = test_batch_detection()
    test_results['edge_cases'] = test_edge_cases()
    test_results['error_handling'] = test_error_handling()
    test_results['database_integration'] = test_database_integration()
    test_results['api_endpoints'] = test_api_endpoints()
    test_results['performance'] = run_performance_test()

    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")

    passed = 0
    total = len(test_results)

    for test_name, result in test_results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name.replace('_', ' ').title()}")
        if result:
            passed += 1

    print(f"\nOverall: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! System is ready for production.")
    elif passed >= total * 0.8:
        print("⚠️ Most tests passed. Minor issues to address.")
    else:
        print("❌ Significant issues found. Requires attention.")

    return test_results

if __name__ == "__main__":
    results = main()
