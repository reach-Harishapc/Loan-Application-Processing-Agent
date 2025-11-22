from typing import Dict

class RiskAssessor:
    """Assess loan risk and make approval decisions."""
    
    def __init__(self):
        pass
    
    def assess_risk(self, applicant_data: Dict, loan_data: Dict, 
                   credit_score: int, eligibility_result: Dict) -> Dict:
        """
        Assess overall loan risk and make decision.
        
        Args:
            applicant_data: Applicant information
            loan_data: Loan details
            credit_score: Calculated credit score
            eligibility_result: Eligibility check result
        
        Returns:
            Risk assessment with decision
        """
        risk_score = 0
        risk_factors = []
        
        # 1. Credit Score Risk (0-30 points)
        if credit_score >= 740:
            credit_risk = 5
        elif credit_score >= 670:
            credit_risk = 15
        elif credit_score >= 580:
            credit_risk = 25
        else:
            credit_risk = 30
        
        risk_score += credit_risk
        risk_factors.append(f"Credit score risk: {credit_risk}/30")
        
        # 2. DTI Ratio Risk (0-25 points)
        dti_ratio = eligibility_result.get('dti_ratio', 0)
        if dti_ratio < 0.30:
            dti_risk = 5
        elif dti_ratio < 0.40:
            dti_risk = 15
        elif dti_ratio < 0.50:
            dti_risk = 25
        else:
            dti_risk = 25
        
        risk_score += dti_risk
        risk_factors.append(f"DTI ratio risk: {dti_risk}/25")
        
        # 3. Loan-to-Income Ratio (0-20 points)
        loan_amount = loan_data.get('amount', 0)
        annual_income = applicant_data.get('annual_income', 1)
        lti_ratio = loan_amount / annual_income if annual_income > 0 else 10
        
        if lti_ratio < 2:
            lti_risk = 5
        elif lti_ratio < 4:
            lti_risk = 10
        elif lti_ratio < 6:
            lti_risk = 15
        else:
            lti_risk = 20
        
        risk_score += lti_risk
        risk_factors.append(f"Loan-to-income risk: {lti_risk}/20")
        
        # 4. Employment Stability (0-15 points)
        employment_years = applicant_data.get('years_employed', 0)
        if employment_years >= 5:
            employment_risk = 0
        elif employment_years >= 2:
            employment_risk = 5
        elif employment_years >= 1:
            employment_risk = 10
        else:
            employment_risk = 15
        
        risk_score += employment_risk
        risk_factors.append(f"Employment risk: {employment_risk}/15")
        
        # 5. Collateral Risk (0-10 points)
        has_collateral = applicant_data.get('has_collateral', False)
        if has_collateral:
            collateral_risk = 0
        else:
            collateral_risk = 10
        
        risk_score += collateral_risk
        risk_factors.append(f"Collateral risk: {collateral_risk}/10")
        
        # Calculate interest rate based on risk
        interest_rate = self._calculate_interest_rate(credit_score, risk_score, loan_data.get('type', 'Personal'))
        
        # Make decision
        decision_result = self._make_decision(risk_score, credit_score, eligibility_result)
        
        return {
            'risk_score': risk_score,
            'risk_level': self._classify_risk_level(risk_score),
            'risk_factors': risk_factors,
            'interest_rate': interest_rate,
            **decision_result
        }
    
    def _calculate_interest_rate(self, credit_score: int, risk_score: int, loan_type: str) -> float:
        """Calculate interest rate based on credit score and risk."""
        # Base rates by loan type
        base_rates = {
            'Personal': 8.0,
            'Auto': 5.5,
            'Mortgage': 4.0,
            'Business': 7.0
        }
        
        base_rate = base_rates.get(loan_type, 8.0)
        
        # Adjust based on credit score
        if credit_score >= 800:
            rate_adjustment = -2.0
        elif credit_score >= 740:
            rate_adjustment = -1.0
        elif credit_score >= 670:
            rate_adjustment = 0.0
        elif credit_score >= 580:
            rate_adjustment = 2.0
        else:
            rate_adjustment = 4.0
        
        # Adjust based on risk score
        risk_adjustment = risk_score * 0.05
        
        final_rate = base_rate + rate_adjustment + risk_adjustment
        
        return round(max(3.0, min(25.0, final_rate)), 2)  # Cap between 3% and 25%
    
    def _classify_risk_level(self, risk_score: int) -> str:
        """Classify overall risk level."""
        if risk_score < 30:
            return 'Low Risk'
        elif risk_score < 50:
            return 'Medium Risk'
        elif risk_score < 70:
            return 'High Risk'
        else:
            return 'Very High Risk'
    
    def _make_decision(self, risk_score: int, credit_score: int, eligibility_result: Dict) -> Dict:
        """Make approval/denial decision."""
        # Check eligibility first
        if not eligibility_result.get('eligible', False):
            return {
                'decision': 'Denied',
                'reason': 'Does not meet eligibility criteria',
                'conditions': eligibility_result.get('reasons', [])
            }
        
        # Decision based on risk and credit
        if risk_score < 30 and credit_score >= 670:
            return {
                'decision': 'Approved',
                'reason': 'Low risk, strong credit profile',
                'conditions': []
            }
        elif risk_score < 50 and credit_score >= 580:
            return {
                'decision': 'Conditionally Approved',
                'reason': 'Moderate risk, acceptable credit',
                'conditions': [
                    'Additional income verification required',
                    'Higher down payment may reduce interest rate',
                    'Co-signer could improve terms'
                ]
            }
        elif risk_score < 70:
            return {
                'decision': 'Conditionally Approved',
                'reason': 'Higher risk profile',
                'conditions': [
                    'Collateral required',
                    'Higher interest rate applied',
                    'Shorter loan term recommended',
                    'Co-signer strongly recommended'
                ]
            }
        else:
            return {
                'decision': 'Denied',
                'reason': 'Risk level too high for approval',
                'conditions': [
                    'Improve credit score by 50+ points',
                    'Reduce existing debt',
                    'Increase income or reduce requested amount',
                    'Reapply in 6 months with improved profile'
                ]
            }

# Global risk assessor
risk_assessor = RiskAssessor()
