"""
Database Models
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Student(db.Model):
    """Student model"""
    __tablename__ = 'students'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(20), unique=True, nullable=False)
    photo_path = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.now)
    
    # Relationship
    attendances = db.relationship('Attendance', backref='student', lazy=True)
    
    def __repr__(self):
        return f"<Student {self.roll_number}: {self.name}>"

class Attendance(db.Model):
    """Attendance record model"""
    __tablename__ = 'attendances'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('students.id'), nullable=False)
    date = db.Column(db.DateTime, default=datetime.now)
    present = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f"<Attendance {self.student_id} on {self.date.date()}>"