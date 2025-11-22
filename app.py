from flask import Flask, render_template, jsonify, request
from credit_scorer import credit_scorer
from eligibility_checker import eligibility_checker
from risk_assessor import risk_assessor
from database import loan_db

app = Flask(__name__)

@app.route('/')
def index():
    """Loan application form."""
    return render_template('apply.html')

@app.route('/track')
def track():
    """Track applications."""
    applications = loan_db.get_applications()
    return render_template('track.html', applications=applications)

@app.route('/api/submit_application', methods=['POST'])
def submit_application():
    """Submit loan application."""
    try:
        data = request.json
        
        # Build applicant data
        applicant_data = {
            'annual_income': float(data['annual_income']),
            'monthly_debt_payments': float(data['monthly_debt']),
            'late_payments': int(data.get('late_payments', 0)),
            'defaults': 0,
            'credit_limit': 10000,  # Simplified
            'credit_used': 3000,
            'years_of_credit': int(data['credit_history_years']),
            'credit_types': ['Credit Card'],
            'recent_inquiries': 1,
            'employment_status': data.get('employment_status', 'Employed'),
            'years_employed': max(1, int(data.get('credit_history_years', 1)) - 1),
            'has_collateral': data['loan_type'] in ['Auto', 'Mortgage', 'Business']
        }
        
        # Calculate credit score
        credit_result = credit_scorer.calculate_credit_score(applicant_data)
        credit_score = credit_result['credit_score']
        applicant_data['credit_score'] = credit_score
        
        # Check eligibility
        loan_amount = float(data['loan_amount'])
        eligibility_result = eligibility_checker.check_eligibility(
            data['loan_type'], applicant_data, loan_amount
        )
        
        # Assess risk
        loan_data = {'type': data['loan_type'], 'amount': loan_amount}
        risk_result = risk_assessor.assess_risk(
            applicant_data, loan_data, credit_score, eligibility_result
        )
        
        # Save application
        application_id = loan_db.create_application({
            'applicant_name': data['applicant_name'],
            'loan_type': data['loan_type'],
            'loan_amount': loan_amount,
            'annual_income': applicant_data['annual_income'],
            'credit_score': credit_score,
            'dti_ratio': eligibility_result['dti_ratio'],
            'decision': risk_result['decision'],
            'interest_rate': risk_result['interest_rate'],
            'risk_score': risk_result['risk_score']
        })
        
        # Save decision
        loan_db.save_decision({
            'application_id': application_id,
            'decision': risk_result['decision'],
            'risk_score': risk_result['risk_score'],
            'conditions': risk_result.get('conditions', [])
        })
        
        return jsonify({
            'success': True,
            'application_id': application_id,
            'credit_score': credit_score,
            'decision': risk_result['decision'],
            'interest_rate': risk_result['interest_rate'],
            'risk_level': risk_result['risk_level'],
            'conditions': risk_result.get('conditions', [])
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5017)
