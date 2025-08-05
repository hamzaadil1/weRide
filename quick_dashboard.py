from flask import Flask, request, render_template, jsonify
import os
from datetime import datetime
import pyttsx3
import threading
import random
from ai_logic.ride_events import on_driver_arrival, on_ride_cancelled, on_safety_issue, on_feedback_request

app = Flask(__name__)

# In-memory storage for demo
call_logs = []
ride_bookings = {}

# Initialize TTS
tts_engine = None
try:
    tts_engine = pyttsx3.init()
    print("✅ Free TTS engine initialized successfully")
except Exception as e:
    print(f"⚠️  TTS initialization error: {e}")

@app.route("/")
def dashboard():
    """Main dashboard route"""
    return render_template('index.html', 
                         total_calls=len(call_logs),
                         active_rides=len(ride_bookings),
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

# Dashboard function trigger routes
@app.route("/arrival", methods=["POST"])
def arrival_trigger():
    phone = request.form['phone']
    result = on_driver_arrival(phone)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'arrival',
        'status': 'success' if result == 'success' else 'attempted',
        'timestamp': datetime.now().isoformat()
    })
    
    if result == "success":
        return "✅ Driver Arrival Call Successful - Voice Message Played!"
    else:
        return "⚠️ Driver Arrival Call Triggered - Voice Output May Have Issues"

@app.route("/cancel", methods=["POST"])
def cancel_trigger():
    phone = request.form['phone']
    result = on_ride_cancelled(phone)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'cancel',
        'status': 'success' if result == 'success' else 'attempted',
        'timestamp': datetime.now().isoformat()
    })
    
    if result == "success":
        return "✅ Cancellation Notice Successful - Voice Message Played!"
    else:
        return "⚠️ Cancellation Notice Sent - Voice Output May Have Issues"

@app.route("/safety", methods=["POST"])
def safety_trigger():
    phone = request.form['phone']
    result = on_safety_issue(phone)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'safety',
        'status': 'success' if result == 'success' else 'attempted',
        'timestamp': datetime.now().isoformat()
    })
    
    if result == "success":
        return "✅ Safety Alert Call Successful - Voice Message Played!"
    else:
        return "⚠️ Safety Alert Triggered - Voice Output May Have Issues"

@app.route("/feedback", methods=["POST"])
def feedback_trigger():
    phone = request.form['phone']
    result = on_feedback_request(phone)
    
    # Log the call
    call_logs.append({
        'id': len(call_logs) + 1,
        'phone': phone,
        'type': 'feedback',
        'status': 'success' if result == 'success' else 'attempted',
        'timestamp': datetime.now().isoformat()
    })
    
    if result == "success":
        return "✅ Feedback Call Successful - Voice Message Played!"
    else:
        return "⚠️ Feedback Call Triggered - Voice Output May Have Issues"

if __name__ == "__main__":
    print("🚀 Starting WeRide AI Caller Dashboard on port 8080...")
    app.run(debug=True, host='0.0.0.0', port=8080)
