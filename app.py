ppfrom flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import User, PurchasePlan
from calculations import get_financial_summary
import data_store
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'

# Simple in-memory product catalog for the shopping mart demo
PRODUCTS = [
    {
        'id': 1,
        'name': 'Classic Ceramic Mug',
        'price': 249.00,
        'category': 'Home',
        'image': 'https://via.placeholder.com/300x200.png?text=Ceramic+Mug',
        'description': 'Durable ceramic mug, 350ml capacity. Dishwasher safe.'
    },
    {
        'id': 2,
        'name': 'Wireless Earbuds',
        'price': 1799.00,
        'category': 'Electronics',
        'image': 'https://via.placeholder.com/300x200.png?text=Earbuds',
        'description': 'Comfortable true-wireless earbuds with long battery life.'
    },
    {
        'id': 3,
        'name': 'Stainless Steel Water Bottle',
        'price': 499.00,
        'category': 'Outdoors',
        'image': 'https://via.placeholder.com/300x200.png?text=Water+Bottle',
        'description': 'Keeps drinks cold for 24 hours and hot for 12 hours.'
    },
    {
        'id': 4,
        'name': 'Notebook - Ruled (A4)',
        'price': 129.00,
        'category': 'Stationery',
        'image': 'https://via.placeholder.com/300x200.png?text=Notebook',
        'description': '200 pages ruled notebook for daily notes and planning.'
    }
]
# Initialize extensions
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Initialize CSV storage
data_store.init_csv_storage()

@login_manager.user_loader
def load_user(user_id):
    user_data = data_store.get_user_by_id(int(user_id))
    if user_data:
        return User(user_data)
    return None

@app.route('/')
def index():
    """Home page with purchase planning form"""
    return render_template('index.html')

@app.route('/result', methods=['POST'])
@login_required
def result():
    """Calculate and display purchase plan results"""
    try:
        # Get form data
        form_data = {
            'name': request.form.get('name'),
            'age': int(request.form.get('age')),
            'city': request.form.get('city'),
            'income': float(request.form.get('income')),
            'expenses': float(request.form.get('expenses')),
            'savings': float(request.form.get('savings')),
            'purchase_type': request.form.get('purchase_type'),
            'item_cost': float(request.form.get('item_cost')),
            'interest_rate': float(request.form.get('interest_rate')),
            'tenure_years': int(request.form.get('tenure_years'))
        }
        
        # Calculate financial summary
        calculations = get_financial_summary(form_data)
        
        # Save to CSV
        plan_data = {
            'user_id': current_user.id,
            'name': form_data['name'],
            'age': form_data['age'],
            'city': form_data['city'],
            'income': form_data['income'],
            'expenses': form_data['expenses'],
            'savings': form_data['savings'],
            'purchase_type': form_data['purchase_type'],
            'item_cost': form_data['item_cost'],
            'interest_rate': form_data['interest_rate'],
            'tenure_years': form_data['tenure_years'],
            'down_payment': calculations['down_payment'],
            'loan_amount': calculations['loan_amount'],
            'monthly_emi': calculations['monthly_emi'],
            'total_payment': calculations['total_payment'],
            'total_interest': calculations['total_interest'],
            'months_to_save': calculations['months_to_save'],
            'advice': '\n'.join(calculations['advice'])
        }
        
        plan = data_store.create_plan(plan_data)
        
        # Prepare data for template
        result_data = {
            **form_data,
            **calculations,
            'plan_id': plan['id']
        }
        
        return render_template('result.html', data=result_data)
        
    except Exception as e:
        flash(f'Error processing your request: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('register.html')
        
        # Check if user exists
        if data_store.get_user_by_username(username):
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if data_store.get_user_by_email(email):
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new user
        from werkzeug.security import generate_password_hash
        password_hash = generate_password_hash(password)
        data_store.create_user(username, email, password_hash)
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login page"""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user_data = data_store.get_user_by_username(username)
        
        if user_data:
            user = User(user_data)
            if user.check_password(password):
                login_user(user)
                flash('Login successful!', 'success')
                next_page = request.args.get('next')
                return redirect(next_page or url_for('index'))
        
        flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/history')
@login_required
def history():
    """Display user's purchase plan history"""
    plans_data = data_store.get_plans_by_user(current_user.id)
    plans = [PurchasePlan(plan_data) for plan_data in plans_data]
    return render_template('history.html', plans=plans)

@app.route('/report/<int:plan_id>')
@login_required
def generate_report(plan_id):
    """Generate and download PDF report for a plan"""
    plan_data = data_store.get_plan_by_id(plan_id)
    
    if not plan_data:
        flash('Plan not found', 'error')
        return redirect(url_for('history'))
    
    plan = PurchasePlan(plan_data)
    
    # Security check
    if plan.user_id != current_user.id:
        flash('Access denied', 'error')
        return redirect(url_for('history'))
    
    # Create PDF in memory
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
    
    # Container for PDF elements
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=1
    )
    elements.append(Paragraph('Purchase Planning Report', title_style))
    elements.append(Spacer(1, 0.3*inch))
    
    # Personal Information
    elements.append(Paragraph('<b>Personal Information</b>', styles['Heading2']))
    personal_data = [
        ['Name:', plan.name],
        ['Age:', str(plan.age)],
        ['City:', plan.city],
        ['Purchase Type:', plan.purchase_type]
    ]
    personal_table = Table(personal_data, colWidths=[2*inch, 4*inch])
    personal_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(personal_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Financial Summary
    elements.append(Paragraph('<b>Financial Summary</b>', styles['Heading2']))
    financial_data = [
        ['Monthly Income:', f'₹{plan.income:,.2f}'],
        ['Monthly Expenses:', f'₹{plan.expenses:,.2f}'],
        ['Current Savings:', f'₹{plan.savings:,.2f}'],
        ['Item Cost:', f'₹{plan.item_cost:,.2f}'],
        ['Interest Rate:', f'{plan.interest_rate}% p.a.'],
        ['Loan Tenure:', f'{plan.tenure_years} years']
    ]
    financial_table = Table(financial_data, colWidths=[2*inch, 4*inch])
    financial_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#ecf0f1')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(financial_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Loan Calculations
    elements.append(Paragraph('<b>Loan Calculations</b>', styles['Heading2']))
    loan_data = [
        ['Down Payment (20%):', f'₹{plan.down_payment:,.2f}'],
        ['Loan Amount:', f'₹{plan.loan_amount:,.2f}'],
        ['Monthly EMI:', f'₹{plan.monthly_emi:,.2f}'],
        ['Total Payment:', f'₹{plan.total_payment:,.2f}'],
        ['Total Interest:', f'₹{plan.total_interest:,.2f}']
    ]
    loan_table = Table(loan_data, colWidths=[2*inch, 4*inch])
    loan_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f5e9')),
        ('BACKGROUND', (0, 2), (0, 2), colors.HexColor('#fff9c4')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey)
    ]))
    elements.append(loan_table)
    elements.append(Spacer(1, 0.3*inch))
    
    # Financial Advice
    if plan.advice:
        elements.append(Paragraph('<b>Financial Advice</b>', styles['Heading2']))
        advice_lines = plan.advice.split('\n')
        for line in advice_lines:
            elements.append(Paragraph(f'• {line}', styles['Normal']))
            elements.append(Spacer(1, 0.1*inch))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f'purchase_plan_{plan.purchase_type}_{plan.id}.pdf',
        mimetype='application/pdf'
    )


# --- Simple shopping mart routes (demo) ---
@app.route('/shop')
def shop():
    """Product listing page (simple demo)"""
    return render_template('shop.html', products=PRODUCTS)


@app.route('/shop/<int:product_id>')
def product_detail(product_id):
    """Product detail page"""
    product = next((p for p in PRODUCTS if p['id'] == product_id), None)
    if not product:
        return render_template('product.html', product=None), 404
    return render_template('product.html', product=product)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
