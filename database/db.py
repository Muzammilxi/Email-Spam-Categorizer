from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Prediction(db.Model):
    __tablename__ = "predictions"

    id = db.Column(db.Integer, primary_key=True)
    email_text = db.Column(db.Text, nullable=False)
    spam_ham_result = db.Column(db.String(16), nullable=False)
    category = db.Column(db.String(32), nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    user_feedback = db.Column(db.String(128), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
