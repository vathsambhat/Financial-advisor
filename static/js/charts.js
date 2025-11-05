// Form Validation
document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('purchaseForm');
    
    if (form) {
        form.addEventListener('submit', function(e) {
            const income = parseFloat(document.getElementById('income').value);
            const expenses = parseFloat(document.getElementById('expenses').value);
            const savings = parseFloat(document.getElementById('savings').value);
            const itemCost = parseFloat(document.getElementById('item_cost').value);
            
            // Validation checks
            if (expenses >= income) {
                alert('Warning: Your expenses are equal to or greater than your income. This may make it difficult to afford loan payments.');
            }
            
            if (savings < 0) {
                alert('Savings cannot be negative.');
                e.preventDefault();
                return false;
            }
            
            if (itemCost <= 0) {
                alert('Item cost must be greater than zero.');
                e.preventDefault();
                return false;
            }
        });
        
        // Real-time income/expense validation
        const incomeInput = document.getElementById('income');
        const expensesInput = document.getElementById('expenses');
        
        function checkFinancials() {
            const income = parseFloat(incomeInput.value) || 0;
            const expenses = parseFloat(expensesInput.value) || 0;
            
            if (income > 0 && expenses > 0) {
                const surplus = income - expenses;
                const surplusPercent = ((surplus / income) * 100).toFixed(1);
                
                if (surplus < 0) {
                    expensesInput.style.borderColor = '#e74c3c';
                } else if (surplusPercent < 20) {
                    expensesInput.style.borderColor = '#f39c12';
                } else {
                    expensesInput.style.borderColor = '#2ecc71';
                }
            }
        }
        
        incomeInput.addEventListener('input', checkFinancials);
        expensesInput.addEventListener('input', checkFinancials);
    }
});

// Number formatting helper
function formatCurrency(num) {
    return '₹' + num.toLocaleString('en-IN', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

// Chart animation configuration
Chart.defaults.animation.duration = 1000;
Chart.defaults.animation.easing = 'easeInOutQuart';
