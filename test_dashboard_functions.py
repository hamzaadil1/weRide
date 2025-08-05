#!/usr/bin/env python3
"""
Test script to directly call dashboard functions without HTTP requests
"""

import sys
import os

# Add the current directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    # Test importing the ride events functions
    from ai_logic.ride_events import (
        on_driver_arrival,
        on_ride_cancelled, 
        on_safety_issue,
        on_feedback_request
    )
    
    print("✅ Successfully imported ride event functions")
    
    # Test phone number
    test_phone = "+1234567890"
    
    # Test each function
    print("\n🔧 Testing Dashboard Function Calls:")
    print("=" * 50)
    
    print("1. Testing Driver Arrival Call:")
    try:
        result = on_driver_arrival(test_phone)
        print(f"   ✅ on_driver_arrival() executed successfully")
        print(f"   📞 Result: {result}")
    except Exception as e:
        print(f"   ❌ Error in on_driver_arrival(): {e}")
    
    print("\n2. Testing Ride Cancellation Notice:")
    try:
        result = on_ride_cancelled(test_phone)
        print(f"   ✅ on_ride_cancelled() executed successfully")
        print(f"   📩 Result: {result}")
    except Exception as e:
        print(f"   ❌ Error in on_ride_cancelled(): {e}")
    
    print("\n3. Testing Safety Issue Alert:")
    try:
        result = on_safety_issue(test_phone)
        print(f"   ✅ on_safety_issue() executed successfully")
        print(f"   🚨 Result: {result}")
    except Exception as e:
        print(f"   ❌ Error in on_safety_issue(): {e}")
    
    print("\n4. Testing Feedback Request Call:")
    try:
        result = on_feedback_request(test_phone)
        print(f"   ✅ on_feedback_request() executed successfully")
        print(f"   📞 Result: {result}")
    except Exception as e:
        print(f"   ❌ Error in on_feedback_request(): {e}")
    
    print("\n" + "=" * 50)
    print("🎯 Dashboard Function Call Test Complete!")
    
except ImportError as e:
    print(f"❌ Import Error: {e}")
    print("Make sure you're running this from the correct directory")

except Exception as e:
    print(f"❌ Unexpected Error: {e}")
