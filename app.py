"""
Main Flask Application
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
from models import db, Student, Attendance
from datetime import datetime
import os

app = Flask(__name__)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db.init_app(app)

# Create tables and sample data
with app.app_context():
    db.create_all()
    
    # Add sample students if database is empty
    if Student.query.count() == 0:
        print("📚 Adding sample students...")
        sample_students = [
            Student(name="John Doe", roll_number="001"),
            Student(name="Jane Smith", roll_number="002"),
            Student(name="Bob Johnson", roll_number="003"),
            Student(name="Alice Brown", roll_number="004"),
            Student(name="Charlie Wilson", roll_number="005")
        ]
        for student in sample_students:
            db.session.add(student)
        db.session.commit()
        print(f"✅ Added {Student.query.count()} sample students")

@app.route('/')
def dashboard():
    """Main dashboard page"""
    students = Student.query.all()
    today = datetime.now().date()
    
    # Get today's attendance
    attendance = Attendance.query.filter(
        db.func.date(Attendance.date) == today
    ).all()
    
    present_ids = [a.student_id for a in attendance]
    
    return render_template('dashboard.html', 
                         students=students, 
                         present_ids=present_ids,
                         date=today.strftime("%B %d, %Y"))

@app.route('/mark_attendance', methods=['POST'])
def mark_attendance():
    """API endpoint to mark attendance"""
    try:
        data = request.json
        roll = data.get('roll')
        
        student = Student.query.filter_by(roll_number=roll).first()
        
        if not student:
            return jsonify({'status': 'error', 'message': 'Student not found'})
        
        # Check if already marked today
        today = datetime.now().date()
        existing = Attendance.query.filter(
            Attendance.student_id == student.id,
            db.func.date(Attendance.date) == today
        ).first()
        
        if existing:
            return jsonify({'status': 'error', 'message': 'Already marked today'})
        
        # Mark attendance
        att = Attendance(student_id=student.id)
        db.session.add(att)
        db.session.commit()
        
        return jsonify({
            'status': 'success', 
            'name': student.name,
            'roll': student.roll_number
        })
        
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/clear_today', methods=['POST'])
def clear_today():
    """Clear today's attendance (BONUS TASK)"""
    try:
        today = datetime.now().date()
        Attendance.query.filter(
            db.func.date(Attendance.date) == today
        ).delete()
        db.session.commit()
        return jsonify({'status': 'success', 'message': 'Today\'s attendance cleared'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/today_attendance')
def today_attendance():
    """API to get today's attendance"""
    today = datetime.now().date()
    attendance = Attendance.query.filter(
        db.func.date(Attendance.date) == today
    ).all()
    
    present = [{
        'name': a.student.name,
        'roll': a.student.roll_number,
        'time': a.date.strftime("%H:%M:%S")
    } for a in attendance]
    
    return jsonify({
        'present': present,
        'count': len(present),
        'date': today.strftime("%Y-%m-%d")
    })

@app.route('/voice_command', methods=['POST'])
def voice_command():
    """Trigger voice assistant"""
    try:
        # Import here to avoid circular imports
        from voice import SimpleVoiceAssistant
        import threading
        
        def run_voice():
            assistant = SimpleVoiceAssistant()
            text = assistant.listen_once()
            if text:
                assistant.process_command(text)
        
        threading.Thread(target=run_voice, daemon=True).start()
        return jsonify({'status': 'listening'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/add_student', methods=['POST'])
def add_student():
    """Add a new student"""
    try:
        data = request.json
        student = Student(
            name=data['name'],
            roll_number=data['roll']
        )
        db.session.add(student)
        db.session.commit()
        return jsonify({'status': 'success', 'id': student.id})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

if __name__ == '__main__':
    app.run(debug=True, port=5000)