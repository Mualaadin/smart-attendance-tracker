"""
Voice Assistant Module
"""

import pyttsx3
import json
import requests
import time
import os

# Try to import Vosk (optional)
try:
    from vosk import Model, KaldiRecognizer
    import pyaudio
    VOSK_AVAILABLE = True
except ImportError:
    VOSK_AVAILABLE = False
    print("⚠️ Vosk not installed. Voice recognition disabled.")

class SimpleVoiceAssistant:
    def __init__(self):
        # Initialize text-to-speech
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.engine.setProperty('volume', 0.9)
        
        # Get available voices
        voices = self.engine.getProperty('voices')
        if voices:
            self.engine.setProperty('voice', voices[0].id)
        
        # Initialize Vosk if available
        self.recognizer = None
        self.vosk_available = VOSK_AVAILABLE
        
        if self.vosk_available:
            try:
                # Try to load Vosk model
                model_path = "vosk-model-small-en-us-0.15"
                if os.path.exists(model_path):
                    self.model = Model(model_path)
                    self.recognizer = KaldiRecognizer(self.model, 16000)
                    print("✅ Vosk model loaded successfully")
                else:
                    print("⚠️ Vosk model not found. Please download from:")
                    print("   https://alphacephei.com/vosk/models")
                    print("   Download: vosk-model-small-en-us-0.15.zip")
                    self.vosk_available = False
            except Exception as e:
                print(f"⚠️ Vosk initialization failed: {e}")
                self.vosk_available = False
    
    def speak(self, text):
        """Convert text to speech"""
        print(f"🤖 Assistant: {text}")
        self.engine.say(text)
        self.engine.runAndWait()
    
    def listen_once(self):
        """Listen for one command (simplified version)"""
        if not self.vosk_available or not self.recognizer:
            # Fallback to keyboard input
            print("\n🎤 Voice recognition not available.")
            print("Enter command manually (or 'quit' to exit):")
            return input("> ")
        
        try:
            p = pyaudio.PyAudio()
            stream = p.open(format=pyaudio.paInt16, channels=1, rate=16000,
                           input=True, frames_per_buffer=4000)
            
            print("\n🎤 Listening... (speak now)")
            self.speak("I'm listening")
            
            # Listen for 4 seconds
            start_time = time.time()
            while time.time() - start_time < 4:
                data = stream.read(4000, exception_on_overflow=False)
                if self.recognizer.AcceptWaveform(data):
                    result = json.loads(self.recognizer.Result())
                    text = result.get('text', '')
                    stream.stop_stream()
                    stream.close()
                    p.terminate()
                    if text:
                        print(f"✅ Recognized: {text}")
                        return text
                    break
            
            stream.stop_stream()
            stream.close()
            p.terminate()
            
            # If no speech detected
            return ""
            
        except Exception as e:
            print(f"❌ Error listening: {e}")
            return ""
    
    def process_command(self, text):
        """Process voice commands"""
        if not text:
            self.speak("I didn't hear anything")
            return
        
        text = text.lower().strip()
        print(f"🔍 Processing: '{text}'")
        
        # Command: who is present / who's present
        if any(phrase in text for phrase in ["who is present", "who's present", "show attendance", "list present"]):
            try:
                response = requests.get('http://localhost:5000/api/today_attendance', timeout=3)
                if response.status_code == 200:
                    data = response.json()
                    present = data.get('present', [])
                    count = data.get('count', 0)
                    
                    if count == 0:
                        self.speak("No one has marked attendance yet today")
                    else:
                        names = [p['name'] for p in present]
                        self.speak(f"There are {count} students present: {', '.join(names)}")
                else:
                    self.speak("Sorry, I couldn't get the attendance information")
            except Exception as e:
                self.speak("Sorry, I'm having trouble connecting to the server")
                print(f"Error: {e}")
        
        # Command: how many students / count
        elif any(phrase in text for phrase in ["how many", "count", "number of students"]):
            try:
                response = requests.get('http://localhost:5000/api/today_attendance', timeout=3)
                if response.status_code == 200:
                    data = response.json()
                    count = data.get('count', 0)
                    self.speak(f"{count} students are present today")
                else:
                    self.speak("Sorry, I couldn't get the count")
            except Exception as e:
                self.speak("Sorry, I'm having trouble connecting")
        
        # Command: mark attendance
        elif any(phrase in text for phrase in ["mark attendance", "mark present", "i am here"]):
            try:
                # For demo, mark John Doe (roll 001)
                response = requests.post('http://localhost:5000/mark_attendance', 
                                       json={'roll': '001'},
                                       timeout=3)
                result = response.json()
                
                if result.get('status') == 'success':
                    self.speak(f"Attendance marked for John Doe")
                elif result.get('message') == 'Already marked today':
                    self.speak("You have already marked attendance today")
                else:
                    self.speak("Sorry, I couldn't mark your attendance")
            except Exception as e:
                self.speak("Sorry, I'm having trouble connecting")
        
        # Command: clear / reset
        elif any(phrase in text for phrase in ["clear today", "reset", "delete all"]):
            try:
                response = requests.post('http://localhost:5000/clear_today', timeout=3)
                if response.status_code == 200:
                    self.speak("Today's attendance has been cleared")
                else:
                    self.speak("Sorry, I couldn't clear the attendance")
            except Exception as e:
                self.speak("Sorry, I'm having trouble connecting")
        
        # Command: help
        elif any(phrase in text for phrase in ["help", "what can you do", "commands"]):
            self.speak("I can help with attendance. Try saying: who is present, mark attendance, how many students, or clear today")
        
        # Unknown command
        else:
            self.speak(f"Sorry, I don't understand '{text}'. Say 'help' for available commands")

# Simple test function
def test_voice():
    """Test voice assistant"""
    assistant = SimpleVoiceAssistant()
    print("\n📢 Voice Assistant Test")
    print("Commands you can try:")
    print("- Who is present?")
    print("- Mark attendance")
    print("- How many students?")
    print("- Clear today")
    print("- Help")
    print("- Quit (type 'quit')\n")
    
    while True:
        text = assistant.listen_once()
        if text.lower() == 'quit':
            assistant.speak("Goodbye!")
            break
        assistant.process_command(text)

if __name__ == '__main__':
    test_voice()