from models import db
from datetime import datetime

class TestRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    serial_number = db.Column(db.String(50), unique=True, nullable=False)
    test_item = db.Column(db.String(100), nullable=False)
    test_result = db.Column(db.String(10), nullable=False)  # 'success' or 'failure'
    test_time = db.Column(db.DateTime, nullable=False)
    received_data = db.Column(db.Text, nullable=False)
    marks = db.relationship('Mark', backref='record', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f"TestRecord('{self.serial_number}', '{self.test_item}', '{self.test_result}')"