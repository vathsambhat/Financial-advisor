# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

Smart Purchase Planning Assistant - A Flask web application that helps users make informed financial decisions for major purchases (flats, cars, bikes) by calculating EMI, loan amounts, down payments, and providing personalized financial advice.

**Tech Stack**: Flask, SQLAlchemy, Flask-Login, ReportLab, SQLite, Chart.js

## Development Commands

### Environment Setup
```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Running the Application
```powershell
# Start Flask development server (automatically creates database on first run)
python app.py
```
The app runs at `http://localhost:5000` with debug mode enabled.

### Database Management
The SQLite database (`purchase_planner.db`) is automatically created when you first run the application. Database migrations are handled through SQLAlchemy's `db.create_all()` in the app context.

**To reset the database**: Delete `purchase_planner.db` file and restart the application.

## Architecture

### Application Structure

**Three-layer architecture**:
1. **Presentation Layer** (`templates/`, `static/`) - Jinja2 templates with Bootstrap styling
2. **Business Logic Layer** (`app.py`, `calculations.py`) - Flask routes and financial calculations
3. **Data Layer** (`models.py`) - SQLAlchemy ORM models

### Core Modules

**`app.py`** - Main Flask application
- Route handlers for all endpoints (index, result, login, register, logout, history, report)
- PDF generation logic using ReportLab
- Flask-Login setup and user loader
- Database initialization

**`calculations.py`** - Financial calculation engine
- EMI calculation using standard formula: `EMI = (P × R × (1 + R)^N) / ((1 + R)^N - 1)`
- Down payment calculation (fixed at 20% of item cost)
- Savings timeline calculator
- Financial advice generator with rule-based logic (EMI thresholds, expense ratios)
- Main entry point: `get_financial_summary(data)` returns complete calculation dictionary

**`models.py`** - Database models
- `User` model: Authentication with password hashing (Werkzeug)
- `PurchasePlan` model: Stores all user purchase plans with financial data
- One-to-many relationship: User → PurchasePlan with cascade delete

### Financial Logic Rules

The advice generation in `calculations.py` uses these thresholds:
- **EMI-to-Income Ratio**: <40% comfortable, 40-60% moderate, >60% warning
- **Expense-to-Income Ratio**: >70% high warning, >50% moderate
- **Savings-to-Cost Ratio**: <10% low, <20% moderate, ≥20% good
- **Post-EMI Surplus**: <10% of income triggers emergency fund warning

### Templates & Static Files

**Templates** (Jinja2 with template inheritance):
- `base.html` - Base template with navbar, flash messages, Chart.js CDN
- `index.html` - Purchase form with real-time validation
- `result.html` - Display calculations with Chart.js visualizations
- `login.html` / `register.html` - Authentication pages
- `history.html` - User's saved purchase plans

**Static Assets**:
- `static/css/style.css` - Custom styling with responsive design
- `static/js/charts.js` - Client-side form validation and Chart.js animation config

### Authentication Flow

Uses Flask-Login with session-based authentication:
1. User registers → password hashed with `werkzeug.security.generate_password_hash`
2. User logs in → `LoginManager` handles session
3. Protected routes use `@login_required` decorator
4. Login view set to `'login'` route

### PDF Report Generation

Reports generated in-memory using ReportLab:
- `BytesIO` buffer prevents disk writes
- Tables styled with custom colors (personal info, financial summary, loan calculations)
- Advice formatted as bullet points with Paragraph elements
- Security check: Ensures user can only access their own reports

## Development Notes

### Database Schema Changes
If you modify `models.py`, delete `purchase_planner.db` and restart to recreate tables. For production, use Flask-Migrate for proper migrations.

### Secret Key
Change `app.config['SECRET_KEY']` in `app.py` before deploying to production. Current value is placeholder.

### Interest Rate Handling
Zero interest rate edge case is handled in `calculate_emi()` to avoid division by zero.

### Currency Display
All currency values display with ₹ symbol and Indian number formatting (`en-IN` locale).

### Testing Calculations
To verify financial calculations, use these formulas from `calculations.py`:
- Down Payment = 20% of item cost
- Loan Amount = Item Cost - Down Payment  
- EMI formula as documented in code
- Total Interest = Total Payment - Loan Amount

### Chart.js Dependency
The application requires internet connection for Chart.js CDN. For offline usage, download Chart.js locally to `static/js/`.

## Key Files Reference

| File | Purpose |
|------|---------|
| `app.py` | Flask app, routes, PDF generation |
| `calculations.py` | All financial formulas and advice logic |
| `models.py` | User and PurchasePlan database models |
| `templates/result.html` | Results display with charts |
| `static/js/charts.js` | Form validation and chart config |
| `requirements.txt` | Python dependencies |

## Common Tasks

**Add new purchase type**: Update form in `index.html` and ensure dropdown value matches database enum constraints.

**Modify EMI formula**: Edit `calculate_emi()` in `calculations.py` - ensure edge cases (zero interest, zero tenure) are handled.

**Change financial thresholds**: Update ratio checks in `generate_financial_advice()` function in `calculations.py`.

**Customize PDF layout**: Modify `generate_report()` function in `app.py` - use ReportLab's Table and Paragraph styling.

**Add new user field**: Update `User` model in `models.py`, delete database, restart app.
