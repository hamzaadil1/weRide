# ai_logic/ride_events.py

import pyttsx3
import pygame
import time
import os
from gtts import gTTS
import tempfile
from ai_logic.call_triggers import (
    arrival_call,
    cancellation_notice,
    safety_alert_call,
    feedback_call
)

# Initialize TTS engine
try:
    tts_engine = pyttsx3.init()
    # Configure voice settings
    voices = tts_engine.getProperty('voices')
    if voices:
        for voice in voices:
            if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                tts_engine.setProperty('voice', voice.id)
                break
    tts_engine.setProperty('rate', 150)
    tts_engine.setProperty('volume', 0.9)
    print("✅ Voice engine initialized")
except Exception as e:
    tts_engine = None
    print(f"⚠️ Voice engine not available: {e}")

# AI Messages
AI_MESSAGES = {
    'arrival': "Hello! Your WeRide driver has arrived at your pickup location. Please come out and look for your driver. Have a safe ride!",
    'safety': "This is WeRide AI safety monitoring. We're checking on your ride. If everything is fine, please press 1. If you need help, press 2.",
    'feedback': "Thank you for using WeRide! How was your ride experience today? Please rate from 1 to 5 stars. 5 being excellent.",
    'cancellation': "Your WeRide booking has been cancelled. We apologize for any inconvenience. You can book a new ride anytime."
}

def play_voice_message(message):
    """Play voice message using TTS"""
    try:
        if tts_engine:
            print(f"🔊 Playing: {message}")
            tts_engine.say(message)
            tts_engine.runAndWait()
            return True
        else:
            # Fallback to Google TTS
            return play_with_gtts(message)
    except Exception as e:
        print(f"❌ Voice playback error: {e}")
        return False

def play_with_gtts(message):
    """Fallback to Google TTS"""
    try:
        pygame.mixer.init()
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
            temp_filename = temp_file.name
        
        tts = gTTS(text=message, lang='en', slow=False)
        tts.save(temp_filename)
        
        pygame.mixer.music.load(temp_filename)
        pygame.mixer.music.play()
        
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        
        os.unlink(temp_filename)
        return True
    except Exception as e:
        print(f"❌ Google TTS error: {e}")
        return False

def on_driver_arrival(phone):
    print("📞 Calling rider for arrival...")
    
    # Play voice message
    message = AI_MESSAGES['arrival']
    voice_success = play_voice_message(message)
    
    # Also trigger the original call function
    call_result = arrival_call(phone)
    
    if voice_success:
        print("✅ Voice message played successfully")
        return "success"
    else:
        print("⚠️ Voice message failed but function executed")
        return "partial"

def on_ride_cancelled(phone):
    print("📩 Sending cancellation notice...")
    
    # Play voice message
    message = AI_MESSAGES['cancellation']
    voice_success = play_voice_message(message)
    
    # Also trigger the original function
    sms_result = cancellation_notice(phone)
    
    if voice_success:
        print("✅ Voice message and SMS sent successfully")
        return "success"
    else:
        print("⚠️ Voice message failed but SMS sent")
        return "partial"

def on_safety_issue(phone):
    print("🚨 Safety alert triggered...")
    
    # Play voice message
    message = AI_MESSAGES['safety']
    voice_success = play_voice_message(message)
    
    # Also trigger the original call function
    call_result = safety_alert_call(phone)
    
    if voice_success:
        print("✅ Safety alert voice message played successfully")
        return "success"
    else:
        print("⚠️ Voice message failed but alert triggered")
        return "partial"

def on_feedback_request(phone):
    print("📞 Feedback call being placed...")
    
    # Play voice message
    message = AI_MESSAGES['feedback']
    voice_success = play_voice_message(message)
    
    # Also trigger the original call function
    call_result = feedback_call(phone)
    
    if voice_success:
        print("✅ Feedback voice message played successfully")
        return "success"
    else:
        print("⚠️ Voice message failed but feedback call triggered")
        return "partial"
