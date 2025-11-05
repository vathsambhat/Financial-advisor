from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    """User model for authentication"""
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship with purchase plans
    plans = db.relationship('PurchasePlan', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set the user password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class PurchasePlan(db.Model):
    """Purchase plan model to store user's financial plans"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Personal information
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    city = db.Column(db.String(100), nullable=False)
    
    # Financial data
    income = db.Column(db.Float, nullable=False)
    expenses = db.Column(db.Float, nullable=False)
    savings = db.Column(db.Float, nullable=False)
    
    # Purchase details
    purchase_type = db.Column(db.String(50), nullable=False)  # Flat, Car, Bike
    item_cost = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, nullable=False)
    tenure_years = db.Column(db.Integer, nullable=False)
    
    # Calculated values
    down_payment = db.Column(db.Float, nullable=False)
    loan_amount = db.Column(db.Float, nullable=False)
    monthly_emi = db.Column(db.Float, nullable=False)
    total_payment = db.Column(db.Float, nullable=False)
    total_interest = db.Column(db.Float, nullable=False)
    months_to_save = db.Column(db.Float)
    
    # Financial advice
    advice = db.Column(db.Text)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<PurchasePlan {self.purchase_type} - {self.name}>'
