"""
Camera Module with Face Detection
"""

import cv2
import os
from flask import Flask, Response, render_template_string, jsonify, request
from datetime import datetime
import requests
import threading

camera_app = Flask(__name__)

# Load pre-trained face detector
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Store known faces
KNOWN_FACES = "known_faces"
os.makedirs(KNOWN_FACES, exist_ok=True)

# Global camera object
camera = None

def get_camera():
    """Get or create camera instance"""
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
        # Set lower resolution for faster processing
        camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return camera

def release_camera():
    """Release camera"""
    global camera
    if camera is not None:
        camera.release()
        camera = None

def gen_frames():
    """Generate frames for video streaming"""
    cam = get_camera()
    
    while True:
        success, frame = cam.read()
        if not success:
            break
        else:
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(60, 60))
            
            # Draw rectangles around faces
            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 3)
                cv2.putText(frame, "Face Detected", (x, y-10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                # Add coordinates
                cv2.putText(frame, f"({x}, {y})", (x, y+h+20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Add info text
            cv2.putText(frame, f"Faces: {len(faces)}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

@camera_app.route('/')
def camera_page():
    """Camera page HTML"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>Camera - Face Detection</title>
        <style>
            body {
                background: #1a1a1a;
                color: white;
                font-family: Arial, sans-serif;
                text-align: center;
                margin: 0;
                padding: 20px;
            }
            h1 { color: #4CAF50; }
            .container {
                max-width: 800px;
                margin: auto;
            }
            .video-container {
                background: #333;
                padding: 10px;
                border-radius: 10px;
                margin: 20px 0;
            }
            img {
                width: 100%;
                border: 3px solid #4CAF50;
                border-radius: 5px;
            }
            button {
                padding: 12px 30px;
                margin: 10px;
                font-size: 16px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                transition: 0.3s;
            }
            .btn-green {
                background: #4CAF50;
                color: white;
            }
            .btn-green:hover {
                background: #45a049;
            }
            .btn-blue {
                background: #2196F3;
                color: white;
            }
            .btn-blue:hover {
                background: #0b7dda;
            }
            .btn-red {
                background: #f44336;
                color: white;
            }
            .btn-red:hover {
                background: #da190b;
            }
            .status {
                background: #333;
                padding: 10px;
                border-radius: 5px;
                margin: 10px 0;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>📷 Face Detection Camera</h1>
            
            <div class="video-container">
                <img src="/video_feed" id="videoFeed">
            </div>
            
            <div class="status" id="status">
                Position your face in the camera
            </div>
            
            <button class="btn-green" onclick="markAttendance()">
                📸 Mark Attendance (Detected Face)
            </button>
            
            <button class="btn-blue" onclick="capturePhoto()">
                💾 Save Photo
            </button>
            
            <button class="btn-red" onclick="closeWindow()">
                ❌ Close Camera
            </button>
            
            <p style="color: #888; margin-top: 20px;">
                Make sure your face is clearly visible
            </p>
        </div>
        
        <script>
            function markAttendance() {
                document.getElementById('status').innerHTML = 'Processing...';
                document.getElementById('status').style.background = '#ff9800';
                
                fetch('/mark_attendance')
                    .then(response => response.json())
                    .then(data => {
                        if (data.success) {
                            document.getElementById('status').innerHTML = 
                                '✅ Attendance marked for: ' + data.name + ' at ' + data.time;
                            document.getElementById('status').style.background = '#4CAF50';
                            
                            // Auto close after 2 seconds
                            setTimeout(() => {
                                if(confirm('Attendance marked! Close camera?')) {
                                    window.close();
                                }
                            }, 2000);
                        } else {
                            document.getElementById('status').innerHTML = 
                                '❌ ' + data.message;
                            document.getElementById('status').style.background = '#f44336';
                        }
                    })
                    .catch(error => {
                        document.getElementById('status').innerHTML = 
                            '❌ Error: ' + error;
                        document.getElementById('status').style.background = '#f44336';
                    });
            }
            
            function capturePhoto() {
                fetch('/capture_photo')
                    .then(response => response.json())
                    .then(data => {
                        if(data.success) {
                            alert('Photo saved: ' + data.filename);
                        } else {
                            alert('Failed to capture photo');
                        }
                    });
            }
            
            function closeWindow() {
                fetch('/release_camera')
                    .then(() => window.close());
            }
        </script>
    </body>
    </html>
    '''

@camera_app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(gen_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')

@camera_app.route('/mark_attendance')
def mark_attendance_from_camera():
    """Mark attendance for detected face"""
    try:
        cam = get_camera()
        success, frame = cam.read()
        
        if not success:
            return jsonify({'success': False, 'message': 'Could not capture image'})
        
        # Detect faces
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(60, 60))
        
        if len(faces) == 0:
            return jsonify({'success': False, 'message': 'No face detected'})
        
        if len(faces) > 1:
            return jsonify({'success': False, 'message': 'Multiple faces detected - please have only one person'})
        
        # Save the face image
        x, y, w, h = faces[0]
        face_img = frame[y:y+h, x:x+w]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"face_{timestamp}.jpg"
        cv2.imwrite(os.path.join(KNOWN_FACES, filename), face_img)
        
        # For demo, mark John Doe (roll 001) as present
        response = requests.post('http://localhost:5000/mark_attendance', 
                               json={'roll': '001'})
        result = response.json()
        
        if result.get('status') == 'success':
            return jsonify({
                'success': True,
                'name': 'John Doe',
                'time': datetime.now().strftime("%H:%M:%S"),
                'photo': filename
            })
        else:
            return jsonify({
                'success': False,
                'message': result.get('message', 'Failed to mark attendance')
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@camera_app.route('/capture_photo')
def capture_photo():
    """Just capture a photo without marking attendance"""
    try:
        cam = get_camera()
        success, frame = cam.read()
        
        if success:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"capture_{timestamp}.jpg"
            cv2.imwrite(os.path.join(KNOWN_FACES, filename), frame)
            return jsonify({'success': True, 'filename': filename})
        return jsonify({'success': False})
    except:
        return jsonify({'success': False})

@camera_app.route('/release_camera')
def release_camera_route():
    """Release camera"""
    release_camera()
    return jsonify({'success': True})

if __name__ == '__main__':
    camera_app.run(debug=True, port=5001)