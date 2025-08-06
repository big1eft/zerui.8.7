from models import db
from datetime import datetime

class Mark(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    date_posted = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    record_id = db.Column(db.Integer, db.ForeignKey('test_record.id'), nullable=False)

    def __repr__(self):
        return f"Mark('{self.content}', '{self.date_posted}')"