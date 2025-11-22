import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate
from dotenv import load_dotenv
import json

from credit_scorer import credit_scorer
from eligibility_checker import eligibility_checker
from document_validator import document_validator
from risk_assessor import risk_assessor
from database import loan_db

# Load environment variables
load_dotenv("../.env")

# Set Google API key
if not os.environ.get('GOOGLE_API_KEY'):
    raise ValueError("GOOGLE_API_KEY not found in environment variables")

# Initialize Gemini
gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

@tool
def process_loan_application(applicant_name: str, loan_type: str, loan_amount: float,
                            annual_income: float, monthly_debt: float, credit_history_years: int,
                            late_payments: int = 0, employment_status: str = "Employed") -> str:
    """
    Process a complete loan application with automated decision.
    Args:
        applicant_name: Applicant's full name
        loan_type: Type of loan (Personal, Auto, Mortgage, Business)
        loan_amount: Requested loan amount
        annual_income: Annual income
        monthly_debt: Monthly debt payments
        credit_history_years: Years of credit history
        late_payments: Number of late payments
        employment_status: Employment status
    Returns:
        JSON string with decision
    """
    try:
        # Build applicant data
        applicant_data = {
            'annual_income': annual_income,
            'monthly_debt_payments': monthly_debt,
            'late_payments': late_payments,
            'defaults': 0,
            'credit_limit': 10000,
            'credit_used': 3000,  # 30% utilization
            'years_of_credit': credit_history_years,
            'credit_types': ['Credit Card', 'Auto Loan'],
            'recent_inquiries': 1,
            'employment_status': employment_status,
            'years_employed': max(1, credit_history_years - 1),
            'has_collateral': loan_type in ['Auto', 'Mortgage', 'Business']
        }
        
        # Calculate credit score
        credit_result = credit_scorer.calculate_credit_score(applicant_data)
        credit_score = credit_result['credit_score']
        applicant_data['credit_score'] = credit_score
        
        # Check eligibility
        eligibility_result = eligibility_checker.check_eligibility(
            loan_type, applicant_data, loan_amount
        )
        
        # Assess risk and make decision
        loan_data = {
            'type': loan_type,
            'amount': loan_amount,
            'term_months': 60
        }
        
        risk_result = risk_assessor.assess_risk(
            applicant_data, loan_data, credit_score, eligibility_result
        )
        
        # Save application
        application_id = loan_db.create_application({
            'applicant_name': applicant_name,
            'loan_type': loan_type,
            'loan_amount': loan_amount,
            'annual_income': annual_income,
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
        
        return json.dumps({
            'application_id': application_id,
            'credit_score': credit_result,
            'eligibility': eligibility_result,
            'risk_assessment': risk_result
        })
    except Exception as e:
        return json.dumps({"error": str(e)})

@tool
def get_loan_recommendation(loan_purpose: str, annual_income: float, existing_debt: float) -> str:
    """
    Get personalized loan recommendations using Gemini.
    Args:
        loan_purpose: Purpose of the loan
        annual_income: Annual income
        existing_debt: Existing monthly debt
    Returns:
        Loan recommendations
    """
    try:
        prompt = f"""Provide loan recommendations for a customer:

Purpose: {loan_purpose}
Annual Income: ${annual_income:,}
Monthly Debt: ${existing_debt:,}

Provide:
1. Recommended loan type
2. Suggested loan amount range
3. Tips to improve approval odds
4. Estimated monthly payment

Keep it under 120 words and practical."""
        
        recommendations = gemini_llm.invoke(prompt).content
        
        return recommendations
    except Exception as e:
        return f"Error: {str(e)}"

# Initialize LLM for agent
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.3)

# Define Tools
tools = [process_loan_application, get_loan_recommendation]

# Define Prompt
prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a Loan Processing AI Assistant for a financial institution.

Your role is to help customers with loan applications and provide guidance.

When processing loans:
- Use process_loan_application to evaluate and decide on applications
- Use get_loan_recommendation for personalized advice
- Always explain credit score impacts
- Be transparent about approval criteria
- Provide clear next steps

Decision Categories:
- Approved: Low risk, meets all criteria
- Conditionally Approved: Acceptable with conditions
- Denied: Does not meet minimum requirements

Remember: Fair lending practices are critical. Decisions are based on objective financial criteria."""),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])

# Create Agent
agent = create_tool_calling_agent(llm, tools, prompt)
agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

def main():
    """Test the loan processing agent."""
    print("\nLoan Application Processing Agent")
    print("=" * 50)
    
    test_input = "Process a Personal loan for $10,000, income $50,000/year, $500/month debt, 5 years credit history"
    
    print(f"\nUser: {test_input}")
    result = agent_executor.invoke({"input": test_input})
    print(f"\nAgent: {result['output']}")

if __name__ == '__main__':
    main()
