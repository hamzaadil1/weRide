from flask import Flask, request, render_template, jsonify
import os
from datetime import datetime
import pyttsx3
import threading
import random
import time

app = Flask(__name__)

# In-memory storage for demo
call_logs = []
ride_bookings = {}

# Initialize TTS with better configuration
tts_engine = None
try:
    tts_engine = pyttsx3.init()
    
    # Configure TTS voice settings
    voices = tts_engine.getProperty('voices')
    if voices:
        # Try to set female voice
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                tts_engine.setProperty('voice', voice.id)
                break
        else:
            # Use first available voice if no female voice found
            tts_engine.setProperty('voice', voices[0].id)
    
    tts_engine.setProperty('rate', 150)  # Speed of speech
    tts_engine.setProperty('volume', 0.9)  # Volume level (0.0 to 1.0)
    print("✅ TTS Engine initialized successfully")
    print(f"   - Voice: {tts_engine.getProperty('voice')}")
    print(f"   - Rate: {tts_engine.getProperty('rate')}")
    print(f"   - Volume: {tts_engine.getProperty('volume')}")
    
except Exception as e:
    print(f"⚠️  TTS initialization error: {e}")

def play_voice_message(message):
    """Play voice message using TTS"""
    try:
        if tts_engine:
            print(f"🔊 Playing voice message: {message}")
            tts_engine.say(message)
            tts_engine.runAndWait()
            print("✅ Voice message completed")
            return True
        else:
            print("❌ TTS engine not available")
            return False
    except Exception as e:
        print(f"❌ Error playing voice message: {e}")
        return False

# Voice message templates
VOICE_MESSAGES = {
    'arrival': [
        "Hello! Your WeRide driver has arrived at your pickup location. Please come out and look for your driver. Have a safe ride!",
        "Good day! This is WeRide AI. Your driver is now waiting at your location. Please come outside when you're ready.",
        "Hi there! Your WeRide driver has reached your pickup point. They're waiting for you outside. Please come out safely."
    ],
    'cancel': [
        "Hello! This is WeRide AI. We're sorry to inform you that your ride has been cancelled. You can book a new ride anytime through our app.",
        "Hi! Your WeRide booking has been cancelled due to driver unavailability. No charges applied. Feel free to book another ride.",
        "This is WeRide AI notification. Your ride booking is cancelled. We apologize for the inconvenience. You can make a new booking immediately."
    ],
    'safety': [
        "This is WeRide AI safety monitoring. We're checking in on your ride. Press 1 if everything is fine and you feel safe. Press 2 if you need immediate assistance.",
        "WeRide safety AI here. How is your ride going? Press 1 if you're comfortable and safe. Press 2 if you have any safety concerns.",
        "Hi, this is WeRide AI conducting a safety check. Press 1 to confirm you're safe and comfortable. Press 2 if you need emergency assistance."
    ],
    'feedback': [
        "Hi! WeRide AI here for your ride feedback. How was your experience? Press 1 for excellent, 2 for good, 3 for average, 4 for poor, or 5 for very poor.",
        "WeRide feedback collection! Please rate your recent trip. Press 1 for 5 stars, 2 for 4 stars, 3 for 3 stars, 4 for 2 stars, or 5 for 1 star.",
        "Hello! How was your WeRide experience? Rate your trip: Press 1 for excellent service, 2 for good, 3 for okay, 4 for poor, or 5 for very poor."
    ]
}

@app.route("/")
def dashboard():
    """Main dashboard route"""
    return render_template('dashboard.html', 
                         total_rides=len(call_logs),
                         active_rides=len([r for r in ride_bookings.values() if r.get('status') == 'active']),
                         total_drivers=5,
                         online_drivers=3,
                         recent_rides=call_logs[-5:] if call_logs else [],
                         calling_status='Free Voice System' if tts_engine else 'Demo Mode')

@app.route("/dashboard")
def real_dashboard():
    """Real dashboard with function testing"""
    # Mock data for dashboard
    total_rides = len(call_logs)
    active_rides = len([r for r in ride_bookings.values() if r.get('status') == 'active'])
    total_drivers = 5  # Mock data
    online_drivers = 3  # Mock data
    
    # Mock recent rides
    recent_rides = []
    for i, log in enumerate(call_logs[-5:]):
        recent_rides.append({
            'id': f"WR{i+1:03d}",
            'status': log.get('type', 'completed'),
            'requested_at': datetime.fromisoformat(log['timestamp']) if 'timestamp' in log else datetime.now()
        })
    
    return render_template('dashboard.html',
                         total_rides=total_rides,
                         active_rides=active_rides, 
                         total_drivers=total_drivers,
                         online_drivers=online_drivers,
                         recent_rides=recent_rides,
                         calling_status='Free Voice System' if tts_engine else 'Demo Mode')

# Dashboard function trigger routes with VOICE OUTPUT
@app.route("/arrival", methods=["POST"])
def arrival_trigger():
    phone = request.form['phone']
    print(f"📱 Processing arrival call for {phone}")
    
    # Select random voice message
    message = random.choice(VOICE_MESSAGES['arrival'])
    
    # Play voice message in a separate thread so it doesn't block the response
    def play_async():
        result = play_voice_message(message)
        print(f"Voice playback result: {'Success' if result else 'Failed'}")
    
    threading.Thread(target=play_async, daemon=True).start()
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'arrival',
        'status': 'success',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    return "✅ Driver Arrival Call Successful - Voice Message Playing!"

@app.route("/cancel", methods=["POST"])
def cancel_trigger():
    phone = request.form['phone']
    print(f"📱 Processing cancellation call for {phone}")
    
    # Select random voice message
    message = random.choice(VOICE_MESSAGES['cancel'])
    
    # Play voice message in a separate thread
    def play_async():
        result = play_voice_message(message)
        print(f"Voice playback result: {'Success' if result else 'Failed'}")
    
    threading.Thread(target=play_async, daemon=True).start()
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'cancel',
        'status': 'success',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    return "✅ Cancellation Notice Successful - Voice Message Playing!"

@app.route("/safety", methods=["POST"])
def safety_trigger():
    phone = request.form['phone']
    print(f"📱 Processing safety call for {phone}")
    
    # Select random voice message
    message = random.choice(VOICE_MESSAGES['safety'])
    
    # Play voice message in a separate thread
    def play_async():
        result = play_voice_message(message)
        print(f"Voice playback result: {'Success' if result else 'Failed'}")
    
    threading.Thread(target=play_async, daemon=True).start()
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'safety',
        'status': 'success',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    return "✅ Safety Alert Call Successful - Voice Message Playing!"

@app.route("/feedback", methods=["POST"])
def feedback_trigger():
    phone = request.form['phone']
    print(f"📱 Processing feedback call for {phone}")
    
    # Select random voice message
    message = random.choice(VOICE_MESSAGES['feedback'])
    
    # Play voice message in a separate thread
    def play_async():
        result = play_voice_message(message)
        print(f"Voice playback result: {'Success' if result else 'Failed'}")
    
    threading.Thread(target=play_async, daemon=True).start()
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'feedback',
        'status': 'success',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    return "✅ Feedback Call Successful - Voice Message Playing!"

# Test route to verify voice is working
@app.route("/test-voice", methods=["GET", "POST"])
def test_voice():
    """Test route to verify voice functionality"""
    message = "This is a test message from WeRide AI dashboard. Voice system is working correctly!"
    
    def play_async():
        result = play_voice_message(message)
        print(f"Test voice result: {'Success' if result else 'Failed'}")
    
    threading.Thread(target=play_async, daemon=True).start()
    
    return "🔊 Test voice message is playing! Check your speakers."

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 WeRide AI Caller Dashboard with Voice Output")
    print("=" * 60)
    print(f"🔊 TTS Status: {'✅ Working' if tts_engine else '❌ Not Available'}")
    print("📍 Dashboard URL: http://localhost:9090/dashboard")
    print("🎯 Test Voice URL: http://localhost:9090/test-voice")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=9090)
