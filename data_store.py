import csv
import os
from datetime import datetime
from typing import Optional, List, Dict

# CSV file paths
USERS_CSV = 'data/users.csv'
PLANS_CSV = 'data/plans.csv'

def init_csv_storage():
    """Initialize CSV files if they don't exist"""
    os.makedirs('data', exist_ok=True)
    
    # Initialize users CSV
    if not os.path.exists(USERS_CSV):
        with open(USERS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'username', 'email', 'password_hash', 'created_at'])
    
    # Initialize plans CSV
    if not os.path.exists(PLANS_CSV):
        with open(PLANS_CSV, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                'id', 'user_id', 'name', 'age', 'city', 'income', 'expenses', 
                'savings', 'purchase_type', 'item_cost', 'interest_rate', 
                'tenure_years', 'down_payment', 'loan_amount', 'monthly_emi', 
                'total_payment', 'total_interest', 'months_to_save', 'advice', 'created_at'
            ])

def get_next_id(csv_file: str) -> int:
    """Get the next available ID for a CSV file"""
    if not os.path.exists(csv_file):
        return 1
    
    with open(csv_file, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        ids = [int(row['id']) for row in reader if row.get('id')]
        return max(ids) + 1 if ids else 1

# User operations
def create_user(username: str, email: str, password_hash: str) -> Dict:
    """Create a new user"""
    user_id = get_next_id(USERS_CSV)
    created_at = datetime.utcnow().isoformat()
    
    with open(USERS_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([user_id, username, email, password_hash, created_at])
    
    return {
        'id': user_id,
        'username': username,
        'email': email,
        'password_hash': password_hash,
        'created_at': created_at
    }

def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Get user by ID"""
    if not os.path.exists(USERS_CSV):
        return None
    
    with open(USERS_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if int(row['id']) == user_id:
                return row
    return None

def get_user_by_username(username: str) -> Optional[Dict]:
    """Get user by username"""
    if not os.path.exists(USERS_CSV):
        return None
    
    with open(USERS_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['username'] == username:
                return row
    return None

def get_user_by_email(email: str) -> Optional[Dict]:
    """Get user by email"""
    if not os.path.exists(USERS_CSV):
        return None
    
    with open(USERS_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row['email'] == email:
                return row
    return None

# Purchase plan operations
def create_plan(plan_data: Dict) -> Dict:
    """Create a new purchase plan"""
    plan_id = get_next_id(PLANS_CSV)
    created_at = datetime.utcnow().isoformat()
    
    with open(PLANS_CSV, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            plan_id,
            plan_data['user_id'],
            plan_data['name'],
            plan_data['age'],
            plan_data['city'],
            plan_data['income'],
            plan_data['expenses'],
            plan_data['savings'],
            plan_data['purchase_type'],
            plan_data['item_cost'],
            plan_data['interest_rate'],
            plan_data['tenure_years'],
            plan_data['down_payment'],
            plan_data['loan_amount'],
            plan_data['monthly_emi'],
            plan_data['total_payment'],
            plan_data['total_interest'],
            plan_data.get('months_to_save', ''),
            plan_data.get('advice', ''),
            created_at
        ])
    
    return {**plan_data, 'id': plan_id, 'created_at': created_at}

def get_plan_by_id(plan_id: int) -> Optional[Dict]:
    """Get purchase plan by ID"""
    if not os.path.exists(PLANS_CSV):
        return None
    
    with open(PLANS_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if int(row['id']) == plan_id:
                return row
    return None

def get_plans_by_user(user_id: int) -> List[Dict]:
    """Get all purchase plans for a user"""
    if not os.path.exists(PLANS_CSV):
        return []
    
    plans = []
    with open(PLANS_CSV, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            if int(row['user_id']) == user_id:
                plans.append(row)
    
    # Sort by created_at descending
    plans.sort(key=lambda x: x['created_at'], reverse=True)
    return plans
