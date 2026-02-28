# Smart Attendance Tracker

A multi-modal attendance tracking system using Computer Vision, Voice Commands, and Web Interface.

## 📋 Features

- 📷 **Face Detection** - Detect faces via webcam and mark attendance using OpenCV
- 🎤 **Voice Commands** - Control the system with speech using Vosk + pyttsx3
- 🌐 **Web Dashboard** - View and manage attendance through a Flask web interface
- 💾 **Database** - Store student and attendance records using SQLAlchemy
- 🗑️ **Clear Button** - Reset today's attendance (Bonus task)

## 🛠️ Technologies Used

- **Python 3.8+** - Core programming language
- **Flask** - Web framework
- **SQLAlchemy** - Database ORM
- **OpenCV** - Computer vision and face detection
- **Vosk** - Speech recognition
- **pyttsx3** - Text-to-speech
- **HTML/CSS/JavaScript** - Frontend interface

## 📁 Project Structure

```
attendance-tracker/
├── run.py              # Main launcher - start here
├── app.py              # Flask web application
├── camera.py           # OpenCV camera module
├── voice.py            # Voice assistant module
├── models.py           # Database models
├── requirements.txt    # Python dependencies
├── .gitignore         # Git ignore file
├── README.md          # This file
├── templates/
│   └── dashboard.html  # Web interface
├── known_faces/       # Captured photos (created when run)
├── instance/          # Database folder (created when run)
└── venv/              # Virtual environment (not on GitHub)
```

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher installed
- Webcam (for face detection feature)
- Microphone (optional, for voice commands)

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/Mualaadin/smart-attendance-tracker.git
   cd smart-attendance-tracker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment**
   
   Windows:
   ```bash
   venv\Scripts\activate
   ```
   
   Mac/Linux:
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

5. **(Optional) Download Vosk model for voice recognition**
   
   Download from: https://alphacephei.com/vosk/models
   
   Get: `vosk-model-small-en-us-0.15.zip`
   
   Extract to project folder

6. **Run the application**
   ```bash
   python run.py
   ```

7. **Open your browser**
   
   Navigate to: http://localhost:5000

## 🎯 How to Use

### Web Dashboard
- View all students and their attendance status
- Manually mark students present by clicking "Mark Present"
- Add new students using the "Add Student" button
- Check statistics (total students, present, absent, attendance rate)

### Camera Attendance
1. Click the **"Camera Attendance"** button
2. Allow camera access when prompted
3. Position your face in the frame (green rectangle will appear)
4. Click **"Mark Attendance"**
5. System will mark John Doe (demo user) as present

### Voice Commands
1. Click the **"Voice Command"** button
2. Say one of these commands:
   - **"Who is present?"** - Lists all present students
   - **"Mark attendance"** - Marks John Doe as present
   - **"How many students?"** - Shows total present count
   - **"Clear today"** - Resets all attendance
   - **"Help"** - Lists all available commands

*Note: If Vosk model is not installed, you can type commands in the terminal*

### Bonus Feature: Clear Button
- Click **"Clear Today"** to reset all attendance for the current day
- Confirmation dialog prevents accidental clearing


## ⚙️ Configuration

### Changing Default Student
In `camera.py`, the demo marks "John Doe" (roll 001) as present. To change this:

```python
# Line ~170 in camera.py
# Change '001' to any student's roll number
response = requests.post('http://localhost:5000/mark_attendance', 
                       json={'roll': '001'})
```

### Adding More Sample Students
In `app.py`, modify the sample_students list:

```python
sample_students = [
    Student(name="Your Name", roll_number="001"),
    Student(name="Another Student", roll_number="002"),
    # Add more students here
]
```

## 🐛 Troubleshooting

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| **"Address already in use"** | Close other programs using ports 5000/5001, or change ports in app.py/camera.py |
| **Camera not working** | Ensure no other app is using camera, allow browser permissions |
| **Voice not recognizing** | Download Vosk model or use text input fallback |
| **Module not found** | Run `pip install -r requirements.txt` again |
| **Database errors** | Delete `instance/attendance.db` and restart |

## 🤝 Contributing

Feel free to fork this project and improve it! Some ideas:
- Add face recognition (identify specific students)
- Export attendance reports to CSV/Excel
- Email notifications for absent students
- Multiple class support

## 📄 License

This project is created for educational purposes

## 👨‍💻 Author

**Eid Muhammad**
- GitHub: [@Mualaadin](https://github.com/Mualaadin)
- Project Repository: [smart-attendance-tracker](https://github.com/Mualaadin/smart-attendance-tracker)

