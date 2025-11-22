import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json

class LoanProcessingDatabase:
    def __init__(self, db_path: str = "loan_processing.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create applications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                applicant_name TEXT,
                loan_type TEXT,
                loan_amount REAL,
                loan_term_months INTEGER,
                annual_income REAL,
                credit_score INTEGER,
                dti_ratio REAL,
                decision TEXT,
                interest_rate REAL,
                risk_score INTEGER,
                status TEXT DEFAULT 'Pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create documents table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id INTEGER,
                document_type TEXT,
                status TEXT DEFAULT 'Pending',
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (application_id) REFERENCES applications(id)
            )
        ''')
        
        # Create decisions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id INTEGER,
                decision TEXT,
                risk_score INTEGER,
                conditions TEXT,
                created_by TEXT DEFAULT 'AI Agent',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (application_id) REFERENCES applications(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_application(self, data: Dict) -> int:
        """Create a loan application."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO applications (applicant_name, loan_type, loan_amount, loan_term_months,
                                    annual_income, credit_score, dti_ratio, decision, 
                                    interest_rate, risk_score, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['applicant_name'],
            data['loan_type'],
            data['loan_amount'],
            data.get('loan_term_months', 60),
            data['annual_income'],
            data.get('credit_score', 0),
            data.get('dti_ratio', 0),
            data.get('decision', 'Pending'),
            data.get('interest_rate', 0),
            data.get('risk_score', 0),
            data.get('status', 'Pending')
        ))
        
        application_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return application_id
    
    def save_decision(self, data: Dict):
        """Save a loan decision."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO decisions (application_id, decision, risk_score, conditions)
            VALUES (?, ?, ?, ?)
        ''', (
            data['application_id'],
            data['decision'],
            data.get('risk_score', 0),
            json.dumps(data.get('conditions', []))
        ))
        
        # Update application
        cursor.execute('''
            UPDATE applications 
            SET decision = ?, status = ?
            WHERE id = ?
        ''', (data['decision'], 'Processed', data['application_id']))
        
        conn.commit()
        conn.close()
    
    def get_applications(self, status: str = None) -> List[Dict]:
        """Get loan applications."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if status:
            cursor.execute('SELECT * FROM applications WHERE status = ? ORDER BY created_at DESC', (status,))
        else:
            cursor.execute('SELECT * FROM applications ORDER BY created_at DESC')
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_application(self, application_id: int) -> Optional[Dict]:
        """Get a specific application."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM applications WHERE id = ?', (application_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None

# Global database instance
loan_db = LoanProcessingDatabase()
