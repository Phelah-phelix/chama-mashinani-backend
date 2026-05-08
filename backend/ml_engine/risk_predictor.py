import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib
import os
from django.conf import settings

class LoanRiskPredictor:
    def __init__(self):
        self.model = None
        self.label_encoder = None
        self.feature_names = None
        self.model_path = os.path.join(settings.ML_MODEL_PATH, 'risk_model.pkl')
        self.encoder_path = os.path.join(settings.ML_MODEL_PATH, 'label_encoder.pkl')
        
    def calculate_realistic_risk(self, features_dict):
        """
        Calculate realistic risk score based on logical rules
        This is more transparent and realistic than pure ML
        """
        score = 0
        reasons = []
        
        # 1. Contribution History (0-30 points)
        history = features_dict.get('contribution_history', 'average')
        if history == 'good':
            score += 5
            reasons.append("✓ Good payment history")
        elif history == 'average':
            score += 15
            reasons.append("⚠️ Average payment history")
        else:  # poor
            score += 30
            reasons.append("❌ Poor payment history")
        
        # 2. Late Payments (0-25 points)
        late_payments = features_dict.get('late_payments_count', 0)
        if late_payments == 0:
            score += 0
            reasons.append("✓ No late payments")
        elif late_payments <= 2:
            score += 10
            reasons.append("⚠️ Few late payments")
        elif late_payments <= 5:
            score += 20
            reasons.append("❌ Multiple late payments")
        else:
            score += 25
            reasons.append("❌ Frequent late payments")
        
        # 3. Loan Amount vs Income Ratio (0-20 points)
        loan_amount = features_dict.get('loan_amount', 0)
        monthly_income = features_dict.get('monthly_income', 1)
        income_ratio = loan_amount / monthly_income if monthly_income > 0 else 10
        
        if income_ratio <= 1:
            score += 0
            reasons.append(f"✓ Loan is {income_ratio:.1f}x monthly income (good)")
        elif income_ratio <= 2:
            score += 8
            reasons.append(f"⚠️ Loan is {income_ratio:.1f}x monthly income (moderate)")
        elif income_ratio <= 3:
            score += 15
            reasons.append(f"❌ Loan is {income_ratio:.1f}x monthly income (high)")
        else:
            score += 20
            reasons.append(f"❌ Loan is {income_ratio:.1f}x monthly income (very high)")
        
        # 4. Months Active (0-15 points)
        months_active = features_dict.get('months_active', 0)
        if months_active >= 24:
            score += 0
            reasons.append(f"✓ Active for {months_active} months (established)")
        elif months_active >= 12:
            score += 5
            reasons.append(f"⚠️ Active for {months_active} months")
        elif months_active >= 6:
            score += 10
            reasons.append(f"⚠️ Active for {months_active} months (newer member)")
        else:
            score += 15
            reasons.append(f"❌ Only active for {months_active} months (very new)")
        
        # 5. Previous Loans (0-10 points)
        previous_loans = features_dict.get('previous_loans', 0)
        if previous_loans == 0:
            score += 0
            reasons.append("✓ No previous loans")
        elif previous_loans <= 2:
            score += 3
            reasons.append("⚠️ Has previous loans")
        elif previous_loans <= 5:
            score += 6
            reasons.append("❌ Multiple previous loans")
        else:
            score += 10
            reasons.append("❌ Many previous loans")
        
        # Cap score at 100
        risk_score = min(score, 100)
        
        # Determine risk level and decision
        if risk_score <= 30:
            risk_level = 'low'
            decision = 'Approve'
            color = 'success'
            recommendation = 'Low risk member. Recommend approval.'
        elif risk_score <= 60:
            risk_level = 'medium'
            decision = 'Manual Review Required'
            color = 'warning'
            recommendation = 'Medium risk. Review member details before approval.'
        else:
            risk_level = 'high'
            decision = 'Reject'
            color = 'danger'
            recommendation = 'High risk. Strongly recommend rejection.'
        
        return {
            'risk_score': risk_score,
            'risk_level': risk_level,
            'decision': decision,
            'color': color,
            'recommendation': recommendation,
            'reasons': reasons,
            'breakdown': {
                'contribution_history': history,
                'late_payments': late_payments,
                'months_active': months_active,
                'previous_loans': previous_loans,
                'loan_to_income_ratio': round(loan_amount / monthly_income, 2) if monthly_income > 0 else 0,
                'loan_amount': loan_amount,
                'monthly_income': monthly_income
            }
        }
    
    def predict_risk(self, features_dict):
        """
        Predict risk using realistic calculations
        """
        # Ensure all required fields exist with defaults
        required_fields = {
            'contribution_history': 'average',
            'months_active': 6,
            'previous_loans': 0,
            'late_payments_count': 0,
            'loan_amount': 50000,
            'monthly_income': 50000,
            'group_size': 10
        }
        
        for field, default in required_fields.items():
            if field not in features_dict or features_dict[field] is None:
                features_dict[field] = default
        
        # Convert to proper types
        features_dict['months_active'] = int(features_dict['months_active'])
        features_dict['previous_loans'] = int(features_dict['previous_loans'])
        features_dict['late_payments_count'] = int(features_dict['late_payments_count'])
        features_dict['loan_amount'] = float(features_dict['loan_amount'])
        features_dict['monthly_income'] = float(features_dict['monthly_income'])
        features_dict['group_size'] = int(features_dict['group_size'])
        
        # Calculate realistic risk
        result = self.calculate_realistic_risk(features_dict)
        
        # Add confidence based on how many factors were evaluated
        result['confidence'] = round(0.85 + (len(result['reasons']) * 0.01), 2)
        result['success'] = True
        
        return result

# Create global instance
predictor = LoanRiskPredictor()