#!/usr/bin/env python3
"""
Local Voice Output Test - Play AI messages using computer speakers
"""

import pyttsx3
import pygame
import time
import os
from gtts import gTTS
import tempfile

# AI Messages
AI_MESSAGES = {
    'arrival': "Hello! Your WeRide driver has arrived at your pickup location. Please come out and look for your driver. Have a safe ride!",
    'safety': "This is WeRide AI safety monitoring. We're checking on your ride. If everything is fine, please press 1. If you need help, press 2.",
    'feedback': "Thank you for using WeRide! How was your ride experience today? Please rate from 1 to 5 stars. 5 being excellent.",
    'cancellation': "Your WeRide booking has been cancelled. We apologize for any inconvenience. You can book a new ride anytime."
}

def play_with_pyttsx3(message):
    """Play message using pyttsx3 (offline TTS)"""
    try:
        print("🎤 Using pyttsx3 (Offline TTS)...")
        engine = pyttsx3.init()
        
        # Configure voice settings
        voices = engine.getProperty('voices')
        if voices:
            # Try to set female voice
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        
        engine.setProperty('rate', 150)  # Speed
        engine.setProperty('volume', 0.9)  # Volume
        
        print(f"📢 Playing: {message}")
        engine.say(message)
        engine.runAndWait()
        return True
        
    except Exception as e:
        print(f"❌ pyttsx3 Error: {e}")
        return False

def play_with_gtts(message):
    """Play message using Google TTS (requires internet)"""
    try:
        print("🌐 Using Google TTS (Online)...")
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.mp3') as temp_file:
            temp_filename = temp_file.name
        
        # Generate TTS
        tts = gTTS(text=message, lang='en', slow=False)
        tts.save(temp_filename)
        
        # Play using pygame
        pygame.mixer.init()
        pygame.mixer.music.load(temp_filename)
        
        print(f"📢 Playing: {message}")
        pygame.mixer.music.play()
        
        # Wait for playback to complete
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        
        # Cleanup
        os.unlink(temp_filename)
        return True
        
    except Exception as e:
        print(f"❌ Google TTS Error: {e}")
        return False

def test_all_voices():
    """Test all AI call types"""
    print("🔊 Testing All AI Voice Messages")
    print("=" * 50)
    
    for call_type, message in AI_MESSAGES.items():
        print(f"\n🎯 Testing {call_type.upper()} call:")
        print("-" * 30)
        
        # Try pyttsx3 first (offline)
        if not play_with_pyttsx3(message):
            # Fallback to Google TTS (online)
            if not play_with_gtts(message):
                print("❌ Both TTS methods failed!")
        
        # Wait between messages
        time.sleep(2)
    
    print("\n✅ Voice output test completed!")

def test_single_message(call_type):
    """Test a single message type"""
    if call_type not in AI_MESSAGES:
        print(f"❌ Invalid call type. Available: {list(AI_MESSAGES.keys())}")
        return
    
    message = AI_MESSAGES[call_type]
    print(f"🎯 Testing {call_type.upper()} message:")
    print(f"📝 Message: {message}")
    print("-" * 50)
    
    # Try pyttsx3 first
    if not play_with_pyttsx3(message):
        # Fallback to Google TTS
        if not play_with_gtts(message):
            print("❌ Both TTS methods failed!")
    
    print("✅ Single message test completed!")

if __name__ == "__main__":
    print("🚗 WeRide AI - Voice Output Test")
    print("=" * 40)
    
    # Initialize pygame for audio
    try:
        pygame.mixer.init()
        print("✅ Audio system initialized")
    except Exception as e:
        print(f"⚠️ Audio initialization warning: {e}")
    
    # Test options
    import sys
    if len(sys.argv) > 1:
        call_type = sys.argv[1].lower()
        test_single_message(call_type)
    else:
        test_all_voices()
