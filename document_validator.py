from typing import Dict, List

class DocumentValidator:
    """Validate loan application documents."""
    
    def __init__(self):
        # Required documents by loan type
        self.required_documents = {
            'Personal': [
                'Government ID',
                'Proof of Income (Pay Stubs)',
                'Bank Statements'
            ],
            'Auto': [
                'Government ID',
                'Proof of Income (Pay Stubs)',
                'Bank Statements',
                'Vehicle Information'
            ],
            'Mortgage': [
                'Government ID',
                'Proof of Income (Pay Stubs or Tax Returns)',
                'Bank Statements',
                'Employment Verification',
                'Property Appraisal'
            ],
            'Business': [
                'Government ID',
                'Business Plan',
                'Tax Returns (Personal & Business)',
                'Bank Statements (Business)',
                'Financial Statements'
            ]
        }
    
    def validate_documents(self, loan_type: str, submitted_documents: List[str]) -> Dict:
        """
        Validate if all required documents are submitted.
        
        Args:
            loan_type: Type of loan
            submitted_documents: List of submitted document types
        
        Returns:
            Validation result
        """
        required = self.required_documents.get(loan_type, [])
        
        if not required:
            return {
                'valid': False,
                'message': f'Unknown loan type: {loan_type}',
                'missing_documents': [],
                'completion_percentage': 0
            }
        
        # Check which documents are missing
        missing = [doc for doc in required if doc not in submitted_documents]
        
        completion_percentage = ((len(required) - len(missing)) / len(required)) * 100
        
        return {
            'valid': len(missing) == 0,
            'required_documents': required,
            'submitted_documents': submitted_documents,
            'missing_documents': missing,
            'completion_percentage': round(completion_percentage, 1),
            'message': 'All documents submitted' if len(missing) == 0 else f'Missing {len(missing)} document(s)'
        }
    
    def get_document_checklist(self, loan_type: str) -> List[str]:
        """Get required document checklist for a loan type."""
        return self.required_documents.get(loan_type, [])

# Global document validator
document_validator = DocumentValidator()
