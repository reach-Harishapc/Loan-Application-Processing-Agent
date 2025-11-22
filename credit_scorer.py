from typing import Dict
import random

class CreditScorer:
    """Calculate credit scores using FICO-style methodology."""
    
    def __init__(self):
        # FICO score range: 300-850
        self.min_score = 300
        self.max_score = 850
    
    def calculate_credit_score(self, applicant_data: Dict) -> Dict:
        """
        Calculate FICO-style credit score (300-850).
        
        Factors:
        - Payment history (35%)
        - Credit utilization (30%)
        - Credit history length (15%)
        - Credit mix (10%)
        - Recent inquiries (10%)
        """
        score = 0
        factors = []
        
        # 1. Payment History (35% = 297 points)
        payment_score = self._calculate_payment_history(applicant_data)
        score += payment_score
        factors.append(f"Payment History: {payment_score}/297")
        
        # 2. Credit Utilization (30% = 255 points)
        utilization_score = self._calculate_credit_utilization(applicant_data)
        score += utilization_score
        factors.append(f"Credit Utilization: {utilization_score}/255")
        
        # 3. Credit History Length (15% = 127 points)
        history_score = self._calculate_credit_history(applicant_data)
        score += history_score
        factors.append(f"Credit History: {history_score}/127")
        
        # 4. Credit Mix (10% = 85 points)
        mix_score = self._calculate_credit_mix(applicant_data)
        score += mix_score
        factors.append(f"Credit Mix: {mix_score}/85")
        
        # 5. Recent Inquiries (10% = 85 points)
        inquiry_score = self._calculate_recent_inquiries(applicant_data)
        score += inquiry_score
        factors.append(f"Recent Inquiries: {inquiry_score}/85")
        
        # Add base score
        final_score = self.min_score + int(score)
        
        # Classify risk tier
        risk_tier = self._classify_risk_tier(final_score)
        
        return {
            'credit_score': final_score,
            'risk_tier': risk_tier,
            'score_factors': factors,
            'default_probability': self._estimate_default_probability(final_score)
        }
    
    def _calculate_payment_history(self, data: Dict) -> int:
        """Calculate payment history score (0-297 points)."""
        late_payments = data.get('late_payments', 0)
        defaults = data.get('defaults', 0)
        
        # Perfect history = 297 points
        score = 297
        
        # Deduct for late payments
        score -= late_payments * 30
        
        # Major deduction for defaults
        score -= defaults * 100
        
        return max(0, score)
    
    def _calculate_credit_utilization(self, data: Dict) -> int:
        """Calculate credit utilization score (0-255 points)."""
        credit_limit = data.get('credit_limit', 10000)
        credit_used = data.get('credit_used', 0)
        
        if credit_limit == 0:
            return 0
        
        utilization = (credit_used / credit_limit) * 100
        
        # Ideal utilization is under 30%
        if utilization < 10:
            return 255
        elif utilization < 30:
            return 230
        elif utilization < 50:
            return 180
        elif utilization < 75:
            return 100
        else:
            return 50
    
    def _calculate_credit_history(self, data: Dict) -> int:
        """Calculate credit history length score (0-127 points)."""
        years_of_credit = data.get('years_of_credit', 0)
        
        # Longer history is better
        if years_of_credit >= 10:
            return 127
        elif years_of_credit >= 7:
            return 110
        elif years_of_credit >= 5:
            return 90
        elif years_of_credit >= 3:
            return 70
        elif years_of_credit >= 1:
            return 40
        else:
            return 10
    
    def _calculate_credit_mix(self, data: Dict) -> int:
        """Calculate credit mix score (0-85 points)."""
        credit_types = data.get('credit_types', [])
        
        # More diverse = better
        num_types = len(credit_types)
        
        if num_types >= 4:
            return 85
        elif num_types == 3:
            return 70
        elif num_types == 2:
            return 50
        elif num_types == 1:
            return 25
        else:
            return 0
    
    def _calculate_recent_inquiries(self, data: Dict) -> int:
        """Calculate recent inquiries score (0-85 points)."""
        inquiries = data.get('recent_inquiries', 0)
        
        # Fewer inquiries = better
        score = 85 - (inquiries * 15)
        return max(0, score)
    
    def _classify_risk_tier(self, score: int) -> str:
        """Classify credit score into risk tiers."""
        if score >= 800:
            return 'Excellent'
        elif score >= 740:
            return 'Very Good'
        elif score >= 670:
            return 'Good'
        elif score >= 580:
            return 'Fair'
        else:
            return 'Poor'
    
    def _estimate_default_probability(self, score: int) -> float:
        """Estimate probability of default based on credit score."""
        # Rough estimates based on industry data
        if score >= 800:
            return 0.02  # 2%
        elif score >= 740:
            return 0.05  # 5%
        elif score >= 670:
            return 0.10  # 10%
        elif score >= 580:
            return 0.25  # 25%
        else:
            return 0.50  # 50%

# Global credit scorer
credit_scorer = CreditScorer()
