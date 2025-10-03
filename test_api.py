#!/usr/bin/env python3
"""
Test script to verify the BC Assessment API is working correctly.
Run this script to test all endpoints.
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:8001"

def test_api():
    print("🔄 Testing BC Assessment Value Lookup API...")
    print("=" * 50)
    
    # Test 1: Root endpoint
    print("\n1. Testing root endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {json.dumps(response.json(), indent=2)}")
            print("   ✅ Root endpoint works!")
        else:
            print("   ❌ Root endpoint failed!")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 2: Health check
    print("\n2. Testing health endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   Response: {json.dumps(response.json(), indent=2)}")
            print("   ✅ Health check works!")
        else:
            print("   ❌ Health check failed!")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Valid address lookup
    print("\n3. Testing valid address lookup...")
    test_address = "1366 Kings Avenue, West Vancouver"
    try:
        response = requests.get(f"{BASE_URL}/assessment", params={"address": test_address})
        print(f"   Status: {response.status_code}")
        print(f"   Query: {test_address}")
        if response.status_code == 200:
            result = response.json()
            if "error" in result:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ❌ Address not found (unexpected)!")
            else:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ✅ Valid address lookup works!")
        else:
            print("   ❌ Valid address lookup failed!")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 4: Invalid address lookup
    print("\n4. Testing invalid address lookup...")
    invalid_address = "9999 Nonexistent Street, Nowhere"
    try:
        response = requests.get(f"{BASE_URL}/assessment", params={"address": invalid_address})
        print(f"   Status: {response.status_code}")
        print(f"   Query: {invalid_address}")
        if response.status_code == 200:
            result = response.json()
            if "error" in result:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ✅ Invalid address handling works!")
            else:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ❌ Invalid address should return error!")
        else:
            print("   ❌ Invalid address test failed!")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 5: Another valid address
    print("\n5. Testing another valid address...")
    test_address2 = "1234 Example Street, Vancouver"
    try:
        response = requests.get(f"{BASE_URL}/assessment", params={"address": test_address2})
        print(f"   Status: {response.status_code}")
        print(f"   Query: {test_address2}")
        if response.status_code == 200:
            result = response.json()
            if "error" in result:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ❌ Address not found (unexpected)!")
            else:
                print(f"   Response: {json.dumps(result, indent=2)}")
                print("   ✅ Second address lookup works!")
        else:
            print("   ❌ Second address lookup failed!")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API Testing Complete!")
    print("\nIf you see ✅ for most tests, the project is working correctly!")
    print("You can also visit http://127.0.0.1:8001/docs for interactive API documentation.")

if __name__ == "__main__":
    print("⚠️  Make sure the API server is running on port 8001 first!")
    print("   Run: python -m uvicorn main:app --host 127.0.0.1 --port 8001")
    print("\nWaiting 3 seconds before testing...")
    time.sleep(3)
    test_api()