#!/usr/bin/env python3
"""
WebRTC AI Caller - Free Alternative to Twilio
Uses browser-based WebRTC calls with AI text-to-speech
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import json
import random
from datetime import datetime
import threading
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*")

# Store active calls and user connections
active_calls = {}
user_connections = {}

# AI Response Templates (same as your Twilio version)
AI_RESPONSES = {
    'booking_confirmed': [
        "Great news! Your WeRide booking has been confirmed. Your ride from {pickup} to {destination} is scheduled. The estimated fare is ${price}. Your booking reference is {booking_id}. You'll receive updates as soon as a driver is assigned. Thank you for choosing WeRide!",
        "Hello! This is WeRide AI Assistant. Your booking is confirmed! We've received your request for a ride from {pickup} to {destination}. Expected cost is ${price}. Reference number: {booking_id}. We're now finding the best driver for you. Stay tuned for updates!"
    ],
    'driver_assigned': [
        "Exciting update! Your WeRide driver {driver_name} has been assigned to your ride. They're driving a {vehicle} with plate number {plate}. Driver rating: {rating} stars. Estimated pickup time: {eta} minutes. They're heading to you now. Get ready for your ride!",
        "Good news from WeRide! Driver {driver_name} is now handling your ride request. Look out for a {vehicle}, license plate {plate}. This driver has maintained a {rating}-star rating. Arrival estimate: {eta} minutes. Please be ready at your pickup location."
    ],
    'driver_arrived': [
        "Your WeRide driver {driver_name} has arrived at your pickup location! Please look for the {vehicle} with plate number {plate}. They should be visible outside your location. If you can see them, please approach the vehicle. Safe travels with WeRide!",
        "Attention! Your driver {driver_name} is now at your pickup spot. The vehicle is a {vehicle}, plate {plate}. Please step outside and look for your driver. Make sure it's the right vehicle before getting in. Have a wonderful journey!"
    ],
    'safety_check': [
        "This is a safety check from WeRide AI. You started your ride with {driver_name} about 10 minutes ago. Are you feeling safe and comfortable? Press 1 if everything is fine, or press 9 if you need immediate assistance. Your safety is our top priority.",
        "WeRide safety monitoring here. How is your current ride going with driver {driver_name}? We want to ensure you feel secure. Press 1 if all is well, or press 9 if you have any concerns. We're here to help keep you safe."
    ],
    'feedback_request': [
        "Thank you for choosing WeRide! You recently completed a ride with {driver_name} from {pickup} to {destination}. We'd love your feedback! Please rate your experience: Press 1 for excellent, 2 for good, 3 for average, or 4 if you had issues. Your input helps us improve!",
        "Hi from WeRide! How was your trip with driver {driver_name}? Your journey from {pickup} to {destination} has been completed. Please share your experience: 1 for amazing, 2 for satisfactory, 3 for okay, or 4 for concerns. Thank you for helping us serve you better!"
    ],
    'ride_completed': [
        "Congratulations! You've successfully completed your WeRide journey to {destination}. Final fare: ${final_price}. Thank you for riding with {driver_name}. We hope you had a pleasant experience. Please rate your ride when you receive our follow-up message. Safe arrival!",
        "WeRide trip completed! You've arrived safely at {destination}. Total cost: ${final_price}. Your driver {driver_name} appreciates your business. We'll send you a receipt shortly. Thank you for choosing WeRide for your transportation needs!"
    ],
    'ride_cancelled': [
        "We sincerely apologize! Your WeRide booking from {pickup} to {destination} has been cancelled due to {reason}. We understand this is inconvenient. Please try booking again, and we'll do our best to find you a driver quickly. No charges have been applied. Sorry for the trouble!",
        "Unfortunately, your WeRide trip from {pickup} to {destination} couldn't proceed because {reason}. We're truly sorry for this disruption. You can rebook immediately through our app. There are no cancellation fees. We appreciate your understanding and look forward to serving you better next time."
    ],
    'payment_reminder': [
        "Friendly reminder from WeRide! Your recent trip payment of ${amount} is pending. Please complete payment through our app to continue enjoying seamless rides. Need help? Contact our support team. Thank you for your prompt attention to this matter.",
        "Hi! This is a payment notification from WeRide. You have an outstanding balance of ${amount} for your recent ride. Please settle this at your convenience through the WeRide app. Questions? Our support team is ready to assist you."
    ]
}

# Call logging
call_logs = []

class WebRTCAICall:
    def __init__(self, phone_number, call_type, context=None):
        self.phone_number = phone_number
        self.call_type = call_type
        self.context = context or {}
        self.call_id = f"call_{int(time.time())}_{random.randint(1000, 9999)}"
        self.status = 'initiated'
        self.created_at = datetime.now()
        
    def get_ai_message(self):
        """Generate AI message based on call type and context"""
        try:
            message_template = random.choice(AI_RESPONSES.get(self.call_type, AI_RESPONSES['booking_confirmed']))
            
            # Fill template with context data
            return message_template.format(
                pickup=self.context.get('pickup', 'your location'),
                destination=self.context.get('destination', 'your destination'),
                price=self.context.get('price', '0'),
                booking_id=self.context.get('booking_id', 'WR12345'),
                driver_name=self.context.get('driver_name', 'your driver'),
                vehicle=self.context.get('vehicle', 'vehicle'),
                plate=self.context.get('plate', 'unknown'),
                rating=self.context.get('rating', '5.0'),
                eta=self.context.get('eta', '5'),
                final_price=self.context.get('final_price', self.context.get('price', '0')),
                reason=self.context.get('reason', 'driver unavailable'),
                amount=self.context.get('amount', self.context.get('price', '0'))
            )
        except Exception as e:
            print(f"Error generating AI message: {e}")
            return "Hello from WeRide AI Assistant. Thank you for using our service."

def make_webrtc_call(phone_number, call_type, context=None):
    """Initiate a WebRTC-based AI call"""
    try:
        # Create call object
        call = WebRTCAICall(phone_number, call_type, context)
        active_calls[call.call_id] = call
        
        # Log the call
        call_logs.append({
            'id': len(call_logs) + 1,
            'phone': phone_number,
            'type': call_type,
            'status': 'initiated',
            'call_id': call.call_id,
            'timestamp': call.created_at.isoformat(),
            'context': context,
            'method': 'webrtc'
        })
        
        # Get AI message
        ai_message = call.get_ai_message()
        
        # Emit call notification to user's browser if connected
        if phone_number in user_connections:
            socketio.emit('incoming_call', {
                'call_id': call.call_id,
                'call_type': call_type,
                'message': ai_message,
                'context': context,
                'timestamp': call.created_at.isoformat()
            }, room=user_connections[phone_number])
        
        # Also emit to admin dashboard
        socketio.emit('new_call_log', {
            'phone': phone_number,
            'type': call_type,
            'status': 'delivered',
            'timestamp': call.created_at.isoformat(),
            'method': 'webrtc'
        })
        
        print(f"📞 WebRTC AI call initiated to {phone_number} - Call ID: {call.call_id}")
        return True
        
    except Exception as e:
        print(f"❌ Error making WebRTC call to {phone_number}: {e}")
        call_logs.append({
            'id': len(call_logs) + 1,
            'phone': phone_number,
            'type': call_type,
            'status': 'failed',
            'error': str(e),
            'timestamp': datetime.now().isoformat(),
            'method': 'webrtc'
        })
        return False

# WebSocket event handlers
@socketio.on('connect')
def handle_connect():
    print(f"Client connected: {request.sid}")

@socketio.on('register_user')
def handle_user_registration(data):
    phone_number = data.get('phone')
    if phone_number:
        user_connections[phone_number] = request.sid
        emit('registration_confirmed', {'status': 'success', 'phone': phone_number})
        print(f"User registered: {phone_number} -> {request.sid}")

@socketio.on('call_response')
def handle_call_response(data):
    call_id = data.get('call_id')
    response = data.get('response')
    
    if call_id in active_calls:
        call = active_calls[call_id]
        call.status = 'responded'
        
        # Log response
        call_logs.append({
            'id': len(call_logs) + 1,
            'phone': call.phone_number,
            'type': f"{call.call_type}_response",
            'status': 'completed',
            'response': response,
            'timestamp': datetime.now().isoformat(),
            'method': 'webrtc'
        })
        
        # Send acknowledgment based on call type and response
        acknowledgment = get_response_acknowledgment(call.call_type, response)
        emit('call_acknowledgment', {
            'call_id': call_id,
            'message': acknowledgment
        })
        
        print(f"📱 Call response received for {call_id}: {response}")

def get_response_acknowledgment(call_type, response):
    """Generate acknowledgment message based on call type and user response"""
    acknowledgments = {
        'driver_arrived': {
            '1': "Great! Have a safe trip with your WeRide driver.",
            '2': "No problem! Your driver will wait a few more minutes for you."
        },
        'safety_check': {
            '1': "Excellent! Enjoy the rest of your ride safely.",
            '9': "We've alerted our support team. Help is on the way."
        },
        'feedback_request': {
            '1': "Thank you for the excellent rating! We're thrilled you had a great experience.",
            '2': "Thanks for your feedback! We're glad your ride was satisfactory.",
            '3': "We appreciate your honest feedback and will work to improve your experience.",
            '4': "Thank you for letting us know. Our team will review your concerns and contact you soon."
        }
    }
    
    return acknowledgments.get(call_type, {}).get(str(response), "Thank you for your response!")

@socketio.on('disconnect')
def handle_disconnect():
    # Remove user from connections
    phone_to_remove = None
    for phone, sid in user_connections.items():
        if sid == request.sid:
            phone_to_remove = phone
            break
    
    if phone_to_remove:
        del user_connections[phone_to_remove]
        print(f"User disconnected: {phone_to_remove}")

# Web routes
@app.route('/')
def index():
    return render_template('webrtc_caller.html')

@app.route('/call-interface/<phone>')
def call_interface(phone):
    """Individual call interface for users"""
    return render_template('call_interface.html', phone=phone)

# API endpoints
@app.route('/api/trigger-webrtc-call', methods=['POST'])
def trigger_webrtc_call():
    """API endpoint to trigger WebRTC AI calls"""
    try:
        data = request.get_json()
        phone_number = data.get('phone')
        call_type = data.get('type', 'booking_confirmed')
        context = data.get('context', {})
        
        if not phone_number:
            return jsonify({'error': 'Phone number required'}), 400
        
        success = make_webrtc_call(phone_number, call_type, context)
        
        if success:
            return jsonify({
                'status': 'success',
                'message': f'WebRTC call initiated to {phone_number}',
                'call_type': call_type,
                'method': 'webrtc'
            })
        else:
            return jsonify({'error': 'Failed to initiate call'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/call-logs')
def get_call_logs():
    """Get all call logs"""
    return jsonify(call_logs[-50:])  # Return last 50 logs

@app.route('/api/active-calls')
def get_active_calls():
    """Get currently active calls"""
    active_call_list = []
    for call_id, call in active_calls.items():
        active_call_list.append({
            'call_id': call_id,
            'phone': call.phone_number,
            'type': call.call_type,
            'status': call.status,
            'created_at': call.created_at.isoformat()
        })
    return jsonify(active_call_list)

if __name__ == '__main__':
    print("🌐 Starting WebRTC AI Caller Server...")
    print("📞 Free AI calling alternative to Twilio")
    print("🔗 Users can receive calls via browser at: /call-interface/<phone_number>")
    socketio.run(app, debug=True, host='0.0.0.0', port=5001)
