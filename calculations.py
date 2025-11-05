import math

def calculate_down_payment(item_cost):
    """Calculate 20% down payment"""
    return item_cost * 0.2

def calculate_loan_amount(item_cost, down_payment):
    """Calculate loan amount after down payment"""
    return item_cost - down_payment

def calculate_emi(principal, annual_rate, tenure_years):
    """
    Calculate monthly EMI using the formula:
    EMI = (P × R × (1 + R)^N) / ((1 + R)^N - 1)
    
    Args:
        principal: Loan amount
        annual_rate: Annual interest rate (percentage)
        tenure_years: Loan tenure in years
    
    Returns:
        Monthly EMI amount
    """
    # Convert annual rate to monthly rate
    monthly_rate = annual_rate / 12 / 100
    
    # Convert years to months
    tenure_months = tenure_years * 12
    
    # Handle zero interest rate case
    if monthly_rate == 0:
        return principal / tenure_months
    
    # EMI calculation
    emi = (principal * monthly_rate * math.pow(1 + monthly_rate, tenure_months)) / \
          (math.pow(1 + monthly_rate, tenure_months) - 1)
    
    return round(emi, 2)

def calculate_total_payment(emi, tenure_years):
    """Calculate total amount to be paid"""
    return emi * tenure_years * 12

def calculate_total_interest(total_payment, principal):
    """Calculate total interest paid"""
    return total_payment - principal

def calculate_months_to_save(down_payment, current_savings, income, expenses):
    """
    Calculate months needed to save for down payment
    
    Returns:
        Number of months needed, or None if not possible
    """
    monthly_savings = income - expenses
    
    if monthly_savings <= 0:
        return None
    
    amount_needed = down_payment - current_savings
    
    if amount_needed <= 0:
        return 0
    
    months = amount_needed / monthly_savings
    return round(months, 1)

def generate_financial_advice(income, expenses, savings, emi, item_cost, down_payment):
    """
    Generate personalized financial advice based on user's situation
    
    Returns:
        List of advice strings
    """
    advice_list = []
    
    # Calculate ratios
    emi_to_income_ratio = (emi / income) * 100 if income > 0 else 0
    expense_to_income_ratio = (expenses / income) * 100 if income > 0 else 0
    savings_to_cost_ratio = (savings / item_cost) * 100 if item_cost > 0 else 0
    
    # EMI Analysis
    if emi_to_income_ratio > 60:
        advice_list.append("⚠️ Your EMI is too high (>60% of income). Consider increasing the loan tenure or down payment to reduce monthly burden.")
    elif emi_to_income_ratio > 40:
        advice_list.append("⚡ Your EMI is moderate (40-60% of income). You should be able to manage it, but keep track of other expenses.")
    else:
        advice_list.append("✅ Great! Your EMI is comfortable (<40% of income). You can comfortably afford this purchase.")
    
    # Expense Analysis
    if expense_to_income_ratio > 70:
        advice_list.append("💡 Your expenses are high (>70% of income). Try reducing non-essential expenses to save more each month.")
    elif expense_to_income_ratio > 50:
        advice_list.append("📊 Your expenses are moderate. Look for areas where you can cut costs to increase savings.")
    
    # Savings Analysis
    if savings_to_cost_ratio < 10:
        advice_list.append("🎯 Your current savings are low (<10% of item cost). Focus on building your savings before applying for a loan.")
    elif savings_to_cost_ratio < 20:
        advice_list.append("💰 Try to increase your savings to at least 20% of the item cost for a better loan deal.")
    else:
        advice_list.append("🌟 Excellent! You have good savings. This will help reduce your loan burden.")
    
    # General advice
    monthly_surplus = income - expenses - emi
    if monthly_surplus < income * 0.1:
        advice_list.append("⚠️ After EMI, you'll have limited surplus. Maintain an emergency fund for unexpected expenses.")
    
    return advice_list

def get_financial_summary(data):
    """
    Calculate complete financial summary from user input
    
    Args:
        data: Dictionary with user's financial and purchase information
    
    Returns:
        Dictionary with all calculations and advice
    """
    # Extract input data
    income = float(data['income'])
    expenses = float(data['expenses'])
    savings = float(data['savings'])
    item_cost = float(data['item_cost'])
    interest_rate = float(data['interest_rate'])
    tenure_years = int(data['tenure_years'])
    
    # Perform calculations
    down_payment = calculate_down_payment(item_cost)
    loan_amount = calculate_loan_amount(item_cost, down_payment)
    monthly_emi = calculate_emi(loan_amount, interest_rate, tenure_years)
    total_payment = calculate_total_payment(monthly_emi, tenure_years)
    total_interest = calculate_total_interest(total_payment, loan_amount)
    months_to_save = calculate_months_to_save(down_payment, savings, income, expenses)
    
    # Generate advice
    advice = generate_financial_advice(income, expenses, savings, monthly_emi, item_cost, down_payment)
    
    return {
        'down_payment': round(down_payment, 2),
        'loan_amount': round(loan_amount, 2),
        'monthly_emi': monthly_emi,
        'total_payment': round(total_payment, 2),
        'total_interest': round(total_interest, 2),
        'months_to_save': months_to_save,
        'advice': advice,
        'emi_to_income_ratio': round((monthly_emi / income) * 100, 1) if income > 0 else 0
    }
