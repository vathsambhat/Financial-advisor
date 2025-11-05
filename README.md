# Smart Purchase Planning Assistant

A comprehensive web-based financial planning application that helps users make informed decisions when planning major purchases like flats, cars, or bikes. The application analyzes your financial condition and provides personalized loan calculations, EMI breakdowns, savings strategies, and actionable financial advice.

## Features

### Core Features
- **User Information Collection**: Capture name, age, and city
- **Financial Data Input**: Income, expenses, savings, item cost, interest rate, and loan tenure
- **Smart Calculations**: Automatic calculation of down payment, loan amount, and EMI
- **Personalized Advice**: Context-aware financial recommendations based on your situation
- **Data Persistence**: Store and retrieve your purchase plans
- **Visual Analytics**: Interactive charts displaying income, expenses, and EMI breakdown

### Advanced Features
- **Multiple Purchase Types**: Support for Flat, Car, and Bike purchases
- **User Authentication**: Secure login and registration system
- **Purchase History**: View all your saved plans in one place
- **PDF Reports**: Generate downloadable reports for your plans
- **Responsive Design**: Mobile-friendly interface that works on all devices
- **Loan Comparison**: Compare EMI across different tenures and interest rates

## Technologies Used

- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Backend**: Python 3.x, Flask
- **Database**: SQLite with SQLAlchemy ORM
- **Authentication**: Flask-Login
- **PDF Generation**: ReportLab
- **Version Control**: Git

## Financial Formulas

### Down Payment Calculation
```
Down Payment = 20% of Item Cost
```

### EMI Calculation
```
EMI = (P × R × (1 + R)^N) / ((1 + R)^N - 1)

Where:
P = Principal loan amount
R = Monthly interest rate (Annual Rate / 12 / 100)
N = Number of months (tenure)
```

### Savings Timeline
```
Months Needed = (Down Payment - Current Savings) / (Income - Expenses)
```

## Financial Advice Rules

The application provides intelligent advice based on:

- **High EMI Warning**: If EMI > 60% of income, suggests increasing tenure or down payment
- **Expense Alert**: If expenses > 70% of income, recommends reducing expenses
- **Savings Threshold**: If savings < 10% of item cost, advises building savings first
- **Comfort Zone**: If EMI < 40% of income, confirms affordability

## Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd smart-purchase-planner
```

2. **Create a virtual environment**
```bash
python -m venv venv
```

3. **Activate virtual environment**
- Windows:
  ```bash
  venv\Scripts\activate
  ```
- macOS/Linux:
  ```bash
  source venv/bin/activate
  ```

4. **Install dependencies**
```bash
pip install -r requirements.txt
```

5. **Initialize the database**
```bash
python app.py
```
The database will be automatically created on first run.

## Usage

1. **Start the application**
```bash
python app.py
```

2. **Access the application**
Open your browser and navigate to `http://localhost:5000`

3. **Register an account**
Create a new account to start planning your purchases

4. **Fill in your details**
- Personal information (name, age, city)
- Financial data (income, expenses, savings)
- Purchase details (type, cost, interest rate, tenure)

5. **View your plan**
Get personalized calculations, advice, and visual analytics

6. **Save and download**
Save your plan to history and download as PDF

## Project Structure

```
smart-purchase-planner/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── calculations.py        # Financial calculation logic
├── templates/
│   ├── base.html         # Base template
│   ├── index.html        # Home page with form
│   ├── result.html       # Results and visualization
│   ├── login.html        # Login page
│   ├── register.html     # Registration page
│   └── history.html      # Purchase history
├── static/
│   ├── css/
│   │   └── style.css     # Application styles
│   └── js/
│       └── charts.js     # Chart.js implementations
├── requirements.txt       # Python dependencies
├── .gitignore            # Git ignore rules
└── README.md             # This file
```

## Routes

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Home page with input form |
| `/result` | POST | Calculate and display results |
| `/login` | GET, POST | User login |
| `/register` | GET, POST | User registration |
| `/logout` | GET | User logout |
| `/history` | GET | View saved plans |
| `/report/<id>` | GET | Download PDF report |

## Future Enhancements

- [ ] Real-time loan rate API integration
- [ ] Currency conversion support
- [ ] Inflation adjustment calculator
- [ ] Investment recommendations
- [ ] Cloud database migration
- [ ] User analytics dashboard
- [ ] Email notifications
- [ ] Mobile application

## Benefits

- Make informed financial decisions
- Understand loan implications before committing
- Visualize your financial capacity
- Track multiple purchase plans
- Get personalized savings advice
- Professional PDF reports for documentation

## System Requirements

- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 100MB free disk space
- Internet connection (for Chart.js CDN)

## License

This project is created for educational and demonstration purposes.

## Contributing

Feel free to fork this project and submit pull requests for any improvements.

## Support

For issues or questions, please open an issue in the repository.

---

**Built with ❤️ using Flask and modern web technologies**
