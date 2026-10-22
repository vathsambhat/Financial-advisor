from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class User(UserMixin):
    """User model for authentication"""
    def __init__(self, user_data: dict):
        self.id = int(user_data['id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.password_hash = user_data['password_hash']
        self.created_at = user_data.get('created_at', '')
    
    def set_password(self, password):
        """Hash and set the user password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check if provided password matches hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_id(self):
        """Return user ID as string for flask-login"""
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.username}>'


class PurchasePlan:
    """Purchase plan model to store user's financial plans"""
    def __init__(self, plan_data: dict):
        self.id = int(plan_data['id']) if 'id' in plan_data else None
        self.user_id = int(plan_data['user_id'])
        self.name = plan_data['name']
        self.age = int(plan_data['age'])
        self.city = plan_data['city']
        self.income = float(plan_data['income'])
        self.expenses = float(plan_data['expenses'])
        self.savings = float(plan_data['savings'])
        self.purchase_type = plan_data['purchase_type']
        self.item_cost = float(plan_data['item_cost'])
        self.interest_rate = float(plan_data['interest_rate'])
        self.tenure_years = int(plan_data['tenure_years'])
        self.down_payment = float(plan_data['down_payment'])
        self.loan_amount = float(plan_data['loan_amount'])
        self.monthly_emi = float(plan_data['monthly_emi'])
        self.total_payment = float(plan_data['total_payment'])
        self.total_interest = float(plan_data['total_interest'])
        self.months_to_save = float(plan_data['months_to_save']) if plan_data.get('months_to_save') else None
        self.advice = plan_data.get('advice', '')
        self.created_at = plan_data.get('created_at', '')
    
    def __repr__(self):
        return f'<PurchasePlan {self.purchase_type} - {self.name}>'
