from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, PurchasePlan
from calculations import get_financial_summary
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.units import inch
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///purchase_planner.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Create database tables
with app.app_context():
    db.create_all()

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
        
        # Save to database
        plan = PurchasePlan(
            user_id=current_user.id,
            name=form_data['name'],
            age=form_data['age'],
            city=form_data['city'],
            income=form_data['income'],
            expenses=form_data['expenses'],
            savings=form_data['savings'],
            purchase_type=form_data['purchase_type'],
            item_cost=form_data['item_cost'],
            interest_rate=form_data['interest_rate'],
            tenure_years=form_data['tenure_years'],
            down_payment=calculations['down_payment'],
            loan_amount=calculations['loan_amount'],
            monthly_emi=calculations['monthly_emi'],
            total_payment=calculations['total_payment'],
            total_interest=calculations['total_interest'],
            months_to_save=calculations['months_to_save'],
            advice='\n'.join(calculations['advice'])
        )
        
        db.session.add(plan)
        db.session.commit()
        
        # Prepare data for template
        result_data = {
            **form_data,
            **calculations,
            'plan_id': plan.id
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
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return render_template('register.html')
        
        # Create new user
        user = User(username=username, email=email)
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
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
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Login successful!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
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
    plans = PurchasePlan.query.filter_by(user_id=current_user.id).order_by(PurchasePlan.created_at.desc()).all()
    return render_template('history.html', plans=plans)

@app.route('/report/<int:plan_id>')
@login_required
def generate_report(plan_id):
    """Generate and download PDF report for a plan"""
    plan = PurchasePlan.query.get_or_404(plan_id)
    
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

if __name__ == '__main__':
    app.run(debug=True, port=5000)
