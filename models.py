from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    predictions = db.relationship('StockPrediction', backref='user', lazy=True)

class StockPrediction(db.Model):
    __tablename__ = 'stock_predictions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    symbol = db.Column(db.String(10), nullable=False)
    horizon = db.Column(db.Integer, nullable=False)
    model_used = db.Column(db.String(30), nullable=False)
    predicted_prices = db.Column(db.Text, nullable=False)
    actual_prices = db.Column(db.Text, nullable=False)
    accuracy_metrics = db.Column(db.Text, nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    recommendation = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class StockHistory(db.Model):
    __tablename__ = 'stock_history'
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), unique=True, nullable=False)
    data = db.Column(db.Text, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class ModelResult(db.Model):
    __tablename__ = 'model_results'
    id = db.Column(db.Integer, primary_key=True)
    symbol = db.Column(db.String(10), nullable=False)
    model_name = db.Column(db.String(30), nullable=False)
    mae = db.Column(db.Float)
    rmse = db.Column(db.Float)
    r2 = db.Column(db.Float)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
