from flask import Flask, request, render_template, jsonify
import os
from datetime import datetime
import pyttsx3
import random
import time

app = Flask(__name__)

# In-memory storage for demo
call_logs = []
ride_bookings = {}

# Initialize TTS with simpler configuration
def init_tts():
    try:
        engine = pyttsx3.init()
        engine.setProperty('rate', 150)
        engine.setProperty('volume', 0.9)
        
        voices = engine.getProperty('voices')
        if voices:
            engine.setProperty('voice', voices[0].id)
        
        print("✅ TTS Engine ready")
        return engine
    except Exception as e:
        print(f"❌ TTS Error: {e}")
        return None

def play_voice_now(message):
    """Play voice message immediately - no threading"""
    try:
        engine = init_tts()
        if engine:
            print(f"🔊 Speaking: {message[:50]}...")
            engine.say(message)
            engine.runAndWait()
            engine.stop()
            print("✅ Voice completed")
            return True
        else:
            print("❌ No TTS engine available")
            return False
    except Exception as e:
        print(f"❌ Voice error: {e}")
        return False

# Voice message templates
MESSAGES = {
    'booking': "Hello! This is WeRide AI assistant. Your ride has been successfully booked. We will call you when a driver accepts your request. Thank you for choosing WeRide!",
    'arrival': "Hello! Your WeRide driver has arrived at your pickup location. Please come out and look for your driver. Have a safe ride!",
    'cancel': "Hello! This is WeRide AI. We're sorry to inform you that your ride has been cancelled. You can book a new ride anytime through our app.",
    'safety': "This is WeRide AI safety monitoring. We're checking in on your ride. Press 1 if everything is fine. Press 2 if you need help.",
    'feedback': "Hi! WeRide AI here for your ride feedback. How was your experience? Press 1 for excellent, 2 for good, 3 for average, or 4 for poor."
}

@app.route("/")
def home():
    return render_template('dashboard.html', 
                         total_rides=len(call_logs),
                         active_rides=len([r for r in ride_bookings.values() if r.get('status') == 'active']),
                         total_drivers=5,
                         online_drivers=3,
                         recent_rides=call_logs[-5:] if call_logs else [],
                         calling_status='Free Voice System')

@app.route("/dashboard")
def dashboard():
    return render_template('dashboard.html',
                         total_rides=len(call_logs),
                         active_rides=len([r for r in ride_bookings.values() if r.get('status') == 'active']),
                         total_drivers=5,
                         online_drivers=3,
                         recent_rides=call_logs[-5:] if call_logs else [],
                         calling_status='Free Voice System')

@app.route("/arrival", methods=["POST"])
def arrival():
    phone = request.form['phone']
    print(f"📱 ARRIVAL CALL for {phone}")
    
    message = MESSAGES['arrival']
    
    # Play voice immediately
    voice_result = play_voice_now(message)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'arrival',
        'status': 'success' if voice_result else 'no_voice',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    if voice_result:
        return "✅ Driver Arrival Call - Voice Message Played Successfully!"
    else:
        return "⚠️ Driver Arrival Call - Voice System Had Issues"

@app.route("/cancel", methods=["POST"])
def cancel():
    phone = request.form['phone']
    print(f"📱 CANCEL CALL for {phone}")
    
    message = MESSAGES['cancel']
    
    # Play voice immediately
    voice_result = play_voice_now(message)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'cancel',
        'status': 'success' if voice_result else 'no_voice',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    if voice_result:
        return "✅ Cancellation Notice - Voice Message Played Successfully!"
    else:
        return "⚠️ Cancellation Notice - Voice System Had Issues"

@app.route("/safety", methods=["POST"])
def safety():
    phone = request.form['phone']
    print(f"📱 SAFETY CALL for {phone}")
    
    message = MESSAGES['safety']
    
    # Play voice immediately
    voice_result = play_voice_now(message)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'safety',
        'status': 'success' if voice_result else 'no_voice',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    if voice_result:
        return "✅ Safety Alert - Voice Message Played Successfully!"
    else:
        return "⚠️ Safety Alert - Voice System Had Issues"

@app.route("/feedback", methods=["POST"])
def feedback():
    phone = request.form['phone']
    print(f"📱 FEEDBACK CALL for {phone}")
    
    message = MESSAGES['feedback']
    
    # Play voice immediately
    voice_result = play_voice_now(message)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'feedback',
        'status': 'success' if voice_result else 'no_voice',
        'message': message,
        'timestamp': datetime.now().isoformat()
    })
    
    if voice_result:
        return "✅ Feedback Call - Voice Message Played Successfully!"
    else:
        return "⚠️ Feedback Call - Voice System Had Issues"

# BOOK A RIDE FUNCTIONALITY
@app.route("/book")
def book_ride():
    """Show the book a ride form"""
    return render_template('book.html')

@app.route("/book", methods=["POST"])
def book_ride_post():
    """Process the ride booking with voice confirmation"""
    name = request.form.get('name')
    phone = request.form.get('phone')
    pickup = request.form.get('pickup', 'Unknown location')
    destination = request.form.get('destination', 'Unknown destination')
    
    if not phone:
        return jsonify({'error': 'Phone number is required'}), 400
    
    # Create booking ID
    booking_id = f"WR{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    # Store booking
    ride_bookings[booking_id] = {
        'id': booking_id,
        'name': name,
        'phone': phone,
        'pickup': pickup,
        'destination': destination,
        'status': 'booked',
        'created_at': datetime.now().isoformat()
    }
    
    # Create personalized booking message
    personalized_message = f"Hello {name}! This is WeRide AI assistant. Your ride has been successfully booked from {pickup} to {destination}. Your booking ID is {booking_id}. We will call you when a driver accepts your request. Thank you for choosing WeRide!"
    
    print(f"📱 BOOKING CONFIRMATION for {phone}")
    print(f"📍 Route: {pickup} → {destination}")
    
    # Play voice confirmation immediately
    voice_result = play_voice_now(personalized_message)
    
    # Log the booking call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'booking',
        'status': 'success' if voice_result else 'no_voice',
        'message': personalized_message,
        'booking_id': booking_id,
        'name': name,
        'pickup': pickup,
        'destination': destination,
        'timestamp': datetime.now().isoformat()
    })
    
    if voice_result:
        return jsonify({
            'success': True,
            'booking_id': booking_id,
            'message': '✅ Ride booked successfully! Voice confirmation played!'
        })
    else:
        return jsonify({
            'success': True,
            'booking_id': booking_id,
            'message': '⚠️ Ride booked successfully! (Voice confirmation had issues)'
        })

@app.route("/test-voice")
def test_voice():
    """Quick voice test"""
    message = "Testing WeRide AI voice system. If you can hear this, the voice output is working correctly!"
    
    voice_result = play_voice_now(message)
    
    if voice_result:
        return "🔊 Test voice played successfully! Check your speakers."
    else:
        return "❌ Voice test failed. Check your audio system."

if __name__ == "__main__":
    print("=" * 50)
    print("🚗 WeRide AI Dashboard - VOICE ENABLED")
    print("=" * 50)
    print("🔊 Dashboard: http://localhost:7070/dashboard")
    print("🎯 Voice Test: http://localhost:7070/test-voice")
    print("=" * 50)
    print("📢 Make sure your speakers are ON!")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=7070)
