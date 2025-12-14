"""
Test script to verify your AI Phone Agent setup
Run: python scripts/test_call.py
"""

import requests
import os
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

def test_backend_connection():
    """Test if backend is running"""
    print("Testing backend connection...")
    try:
        response = requests.get(f"{BACKEND_URL}/health")
        if response.status_code == 200:
            print("✅ Backend is running!")
            return True
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        print(f"   Make sure backend is running: uvicorn app.main:app --reload")
        return False

def test_api_keys():
    """Verify API keys are set"""
    print("\nChecking API keys...")
    
    required_keys = [
        "VAPI_API_KEY",
        "OPENAI_API_KEY",
        "TWILIO_ACCOUNT_SID",
        "TWILIO_AUTH_TOKEN",
        "TWILIO_PHONE_NUMBER"
    ]
    
    all_set = True
    for key in required_keys:
        value = os.getenv(key)
        if value:
            masked = value[:8] + "..." if len(value) > 8 else "***"
            print(f"✅ {key}: {masked}")
        else:
            print(f"❌ {key}: Not set")
            all_set = False
    
    return all_set

def test_database():
    """Test database connectivity"""
    print("\nTesting database...")
    try:
        response = requests.get(f"{BACKEND_URL}/api/calls/stats/summary")
        if response.status_code == 200:
            stats = response.json()
            print(f"✅ Database connected!")
            print(f"   Total calls: {stats['total_calls']}")
            return True
        else:
            print(f"❌ Database error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def main():
    print("=" * 50)
    print("AI PHONE AGENT - SYSTEM TEST")
    print("=" * 50)
    
    tests_passed = 0
    tests_total = 3
    
    # Test 1: Backend
    if test_backend_connection():
        tests_passed += 1
    
    # Test 2: API Keys
    if test_api_keys():
        tests_passed += 1
    
    # Test 3: Database
    if test_database():
        tests_passed += 1
    
    print("\n" + "=" * 50)
    print(f"RESULTS: {tests_passed}/{tests_total} tests passed")
    print("=" * 50)
    
    if tests_passed == tests_total:
        print("\n✅ All systems operational!")
        print("\nNext steps:")
        print("1. Open http://localhost:8501 (Streamlit dashboard)")
        print("2. Click 'Run Setup' to create VAPI assistant")
        print("3. Call your Twilio number to test")
    else:
        print("\n⚠️  Some tests failed. Please check:")
        print("1. Backend is running (uvicorn app.main:app --reload)")
        print("2. All API keys are set in .env file")
        print("3. Database is initialized")
    
    print()

if __name__ == "__main__":
    main()