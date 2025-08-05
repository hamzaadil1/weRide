# ai_logic/call_triggers.py

import os
import json
import requests
from dotenv import load_dotenv
from datetime import datetime
import random
import time

load_dotenv()

# ZegoCloud Configuration
ZEGO_APP_ID = 691709048
ZEGO_SERVER_SECRET = 'd3ea93aaa4ad0912d5f6681d3ec3d04'
NGROK_BASE = os.getenv('NGROK_BASE', 'https://d927b573d4be.ngrok-free.app')

# AI Messages for different call types
AI_MESSAGES = {
    'arrival': "Hello! Your WeRide driver has arrived at your pickup location. Please come out and look for your driver. Have a safe ride!",
    'cancellation': "Your WeRide booking has been cancelled. We apologize for any inconvenience. You can book a new ride anytime.",
    'safety': "This is WeRide AI safety monitoring. We're checking on your ride. If everything is fine, please press 1. If you need help, press 2.",
    'feedback': "Thank you for using WeRide! How was your ride experience today? Please rate from 1 to 5 stars. 5 being excellent."
}

def make_zego_ai_call(phone, call_type):
    """Make an AI call using ZegoCloud WebRTC"""
    try:
        # Generate unique call session
        call_id = f"ai_call_{int(time.time())}_{random.randint(1000, 9999)}"
        room_id = f"room_{phone.replace('+', '')}_{int(time.time())}"
        
        # Get AI message for call type
        message = AI_MESSAGES.get(call_type, "This is an AI call from WeRide.")
        
        # Create call session data
        call_data = {
            'call_id': call_id,
            'room_id': room_id,
            'phone': phone,
            'message': message,
            'call_type': call_type,
            'timestamp': datetime.now().isoformat(),
            'status': 'initiated'
        }
        
        print(f"📞 ZegoCloud AI Call initiated:")
        print(f"   📱 To: {phone}")
        print(f"   🎤 Message: {message}")
        print(f"   🆔 Call ID: {call_id}")
        print(f"   🏠 Room ID: {room_id}")
        
        # Store call in local session (you can extend this to database)
        store_call_session(call_data)
        
        # Trigger WebRTC call interface
        call_url = f"{NGROK_BASE}/zego-webcall?room={room_id}&phone={phone}&message={message.replace(' ', '%20')}"
        
        print(f"🌐 Call Interface URL: {call_url}")
        
        return {
            'success': True,
            'call_id': call_id,
            'room_id': room_id,
            'call_url': call_url,
            'message': message
        }
        
    except Exception as e:
        print(f"❌ ZegoCloud Call Error: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def store_call_session(call_data):
    """Store call session data locally"""
    try:
        # Create calls directory if it doesn't exist
        calls_dir = 'call_sessions'
        if not os.path.exists(calls_dir):
            os.makedirs(calls_dir)
        
        # Save call data to JSON file
        filename = f"{calls_dir}/call_{call_data['call_id']}.json"
        with open(filename, 'w') as f:
            json.dump(call_data, f, indent=2)
        
        print(f"💾 Call session saved: {filename}")
        
    except Exception as e:
        print(f"❌ Error storing call session: {e}")

def send_notification_sms(phone, message):
    """Send notification SMS (placeholder for free SMS service)"""
    print(f"📩 SMS Notification:")
    print(f"   📱 To: {phone}")
    print(f"   💬 Message: {message}")
    print(f"   ℹ️  (Using free notification system - no actual SMS sent)")
    return True

# Updated function calls
def arrival_call(phone):
    result = make_zego_ai_call(phone, 'arrival')
    return result.get('call_id') if result.get('success') else None

def cancellation_notice(phone):
    message = "Your WeRide booking has been cancelled. We apologize for any inconvenience."
    return send_notification_sms(phone, message)

def safety_alert_call(phone):
    result = make_zego_ai_call(phone, 'safety')
    return result.get('call_id') if result.get('success') else None

def feedback_call(phone):
    result = make_zego_ai_call(phone, 'feedback')
    return result.get('call_id') if result.get('success') else None
