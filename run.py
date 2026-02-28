"""
MAIN LAUNCHER - Run this file to start everything
python run.py
"""

import threading
import time
import webbrowser
import os
import sys

def run_flask():
    """Run the main Flask app"""
    from app import app
    app.run(port=5000, debug=False, use_reloader=False)

def run_camera():
    """Run the camera server"""
    from camera import camera_app
    camera_app.run(port=5001, debug=False, use_reloader=False)

def setup_folders():
    """Create necessary folders"""
    folders = ['known_faces', 'templates', 'instance']
    for folder in folders:
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(f"✅ Created folder: {folder}")

def check_vosk_model():
    """Check if Vosk model exists"""
    if not os.path.exists("vosk-model-small-en-us-0.15"):
        print("""
⚠️  VOSK MODEL NOT FOUND!
Please download from: https://alphacephei.com/vosk/models
Download: vosk-model-small-en-us-0.15.zip
Extract to this folder as 'vosk-model-small-en-us-0.15'
        """)
        return False
    return True

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════╗
    ║   SMART ATTENDANCE TRACKER - v1.0    ║
    ║         Starting all services...      ║
    ╚══════════════════════════════════════╝
    """)
    
    # Setup
    setup_folders()
    
    # Check Vosk (optional - voice will still work without it)
    check_vosk_model()
    
    # Start servers in background
    print("📱 Starting Flask server on port 5000...")
    threading.Thread(target=run_flask, daemon=True).start()
    time.sleep(2)
    
    print("📷 Starting Camera server on port 5001...")
    threading.Thread(target=run_camera, daemon=True).start()
    time.sleep(2)
    
    # Open browser
    print("\n🌐 Opening browser to main dashboard...")
    webbrowser.open('http://localhost:5000')
    
    print("""
    ╔══════════════════════════════════════╗
    ║  ✅ ALL SERVICES RUNNING!            ║
    ║  Main app: http://localhost:5000     ║
    ║  Camera:   http://localhost:5001     ║
    ║                                      ║
    ║  Press Ctrl+C to stop                ║
    ╚══════════════════════════════════════╝
    """)
    
    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n👋 Shutting down... Goodbye!")
        sys.exit(0)