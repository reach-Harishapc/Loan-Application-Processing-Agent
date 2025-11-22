from typing import Dict

class EligibilityChecker:
    """Check loan eligibility based on various criteria."""
    
    def __init__(self):
        # Loan type requirements
        self.loan_requirements = {
            'Personal': {
                'min_credit_score': 580,
                'max_dti_ratio': 0.43,  # 43%
                'min_income': 20000,
                'employment_required': True,
                'collateral_required': False
            },
            'Auto': {
                'min_credit_score': 600,
                'max_dti_ratio': 0.45,
                'min_income': 25000,
                'employment_required': True,
                'collateral_required': True,  # The car
                'max_loan_to_value': 1.25  # 125% of car value
            },
            'Mortgage': {
                'min_credit_score': 620,
                'max_dti_ratio': 0.43,
                'min_income': 40000,
                'employment_required': True,
                'collateral_required': True,  # The home
                'min_down_payment_percent': 3.5
            },
            'Business': {
                'min_credit_score': 650,
                'max_dti_ratio': 0.50,
                'min_income': 50000,
                'employment_required': False,
                'collateral_required': True,
                'business_plan_required': True
            }
        }
    
    def check_eligibility(self, loan_type: str, applicant_data: Dict, 
                         loan_amount: float) -> Dict:
        """
        Check if applicant meets eligibility criteria.
        
        Args:
            loan_type: Type of loan (Personal, Auto, Mortgage, Business)
            applicant_data: Applicant information
            loan_amount: Requested loan amount
        
        Returns:
            Eligibility result with reasons
        """
        requirements = self.loan_requirements.get(loan_type)
        
        if not requirements:
            return {
                'eligible': False,
                'reasons': [f'Unknown loan type: {loan_type}']
            }
        
        eligible = True
        reasons = []
        
        # 1. Credit Score Check
        credit_score = applicant_data.get('credit_score', 0)
        if credit_score < requirements['min_credit_score']:
            eligible = False
            reasons.append(f'Credit score {credit_score} is below minimum {requirements["min_credit_score"]}')
        else:
            reasons.append(f'✓ Credit score {credit_score} meets requirement')
        
        # 2. DTI Ratio Check
        dti_ratio = self.calculate_dti_ratio(applicant_data, loan_amount)
        if dti_ratio > requirements['max_dti_ratio']:
            eligible = False
            reasons.append(f'DTI ratio {dti_ratio:.1%} exceeds maximum {requirements["max_dti_ratio"]:.1%}')
        else:
            reasons.append(f'✓ DTI ratio {dti_ratio:.1%} is acceptable')
        
        # 3. Income Check
        annual_income = applicant_data.get('annual_income', 0)
        if annual_income < requirements['min_income']:
            eligible = False
            reasons.append(f'Income ${annual_income:,} is below minimum ${requirements["min_income"]:,}')
        else:
            reasons.append(f'✓ Income ${annual_income:,} meets requirement')
        
        # 4. Employment Check
        if requirements['employment_required']:
            employment_status = applicant_data.get('employment_status', '')
            if employment_status not in ['Employed', 'Self-Employed']:
                eligible = False
                reasons.append('Employment verification required')
            else:
                reasons.append(f'✓ Employment status: {employment_status}')
        
        # 5. Collateral Check (for specific loan types)
        if requirements['collateral_required']:
            has_collateral = applicant_data.get('has_collateral', False)
            if not has_collateral:
                eligible = False
                reasons.append('Collateral required for this loan type')
            else:
                reasons.append('✓ Collateral provided')
        
        # 6. Special checks for specific loan types
        if loan_type == 'Auto':
            car_value = applicant_data.get('car_value', 0)
            if car_value > 0 and loan_amount > car_value * requirements['max_loan_to_value']:
                eligible = False
                reasons.append(f'Loan amount exceeds {requirements["max_loan_to_value"]*100}% of car value')
        
        if loan_type == 'Mortgage':
            home_value = applicant_data.get('home_value', 0)
            down_payment = applicant_data.get('down_payment', 0)
            if home_value > 0:
                down_payment_pct = (down_payment / home_value) * 100
                if down_payment_pct < requirements['min_down_payment_percent']:
                    eligible = False
                    reasons.append(f'Down payment {down_payment_pct:.1f}% is below minimum {requirements["min_down_payment_percent"]}%')
                else:
                    reasons.append(f'✓ Down payment {down_payment_pct:.1f}% is sufficient')
        
        if loan_type == 'Business':
            if requirements.get('business_plan_required'):
                has_plan = applicant_data.get('has_business_plan', False)
                if not has_plan:
                    eligible = False
                    reasons.append('Business plan required')
                else:
                    reasons.append('✓ Business plan provided')
        
        return {
            'eligible': eligible,
            'loan_type': loan_type,
            'loan_amount': loan_amount,
            'dti_ratio': dti_ratio,
            'reasons': reasons
        }
    
    def calculate_dti_ratio(self, applicant_data: Dict, new_loan_amount: float = 0) -> float:
        """
        Calculate Debt-to-Income ratio.
        
        DTI = (Total Monthly Debt Payments / Gross Monthly Income)
        """
        annual_income = applicant_data.get('annual_income', 1)
        monthly_income = annual_income / 12
        
        if monthly_income == 0:
            return 1.0  # 100% DTI if no income
        
        # Existing monthly debt payments
        monthly_debt = applicant_data.get('monthly_debt_payments', 0)
        
        # Estimate monthly payment for new loan (simplified: 1% of loan amount)
        if new_loan_amount > 0:
            estimated_monthly_payment = new_loan_amount * 0.01
            monthly_debt += estimated_monthly_payment
        
        dti_ratio = monthly_debt / monthly_income
        return round(dti_ratio, 4)

# Global eligibility checker
eligibility_checker = EligibilityChecker()
