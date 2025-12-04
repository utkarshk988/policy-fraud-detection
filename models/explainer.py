import pandas as pd
import numpy as np

class FraudExplainer:
    def __init__(self, model):
        self.model = model
        self.thresholds = {
            'claim_amount_high': 15000,
            'claim_amount_very_high': 20000,
            'repair_ratio_high': 0.85,
            'claim_freq_high': 2,
            'policy_age_new': 90,
            'policy_age_very_new': 30,
        }
        
    def initialize_explainer(self, X_background):
        """Initialize explainer - rule-based version"""
        # Calculate thresholds from background data
        self.thresholds = {
            'claim_amount_high': X_background['claim_amount'].quantile(0.90) if 'claim_amount' in X_background.columns else 15000,
            'claim_amount_very_high': X_background['claim_amount'].quantile(0.95) if 'claim_amount' in X_background.columns else 20000,
            'repair_ratio_high': 0.85,
            'claim_freq_high': 2,
            'policy_age_new': 90,
            'policy_age_very_new': 30,
        }
        
    def explain_prediction(self, claim_data, claim_features):
        """Generate human-readable explanation for a prediction"""
        explanations = []
        risk_score = 0
        
        # Analyze claim amount
        claim_amount = claim_data.get('claim_amount', 0)
        if claim_amount > self.thresholds.get('claim_amount_very_high', 20000):
            explanations.append(f"🔴 Very high claim amount: ${claim_amount:,.2f} (top 5%)")
            risk_score += 3
        elif claim_amount > self.thresholds.get('claim_amount_high', 15000):
            explanations.append(f"🟡 High claim amount: ${claim_amount:,.2f} (top 10%)")
            risk_score += 2
        
        # Analyze repair-to-claim ratio
        repair_cost = claim_data.get('repair_cost', 0)
        if claim_amount > 0:
            repair_ratio = repair_cost / claim_amount
            if repair_ratio > 0.95:
                explanations.append(f"🔴 Repair cost (${repair_cost:,.2f}) is {repair_ratio:.1%} of claim - suspiciously high")
                risk_score += 3
            elif repair_ratio > 0.85:
                explanations.append(f"🟡 Repair cost (${repair_cost:,.2f}) is {repair_ratio:.1%} of claim - unusually high")
                risk_score += 2
        
        # Analyze claim frequency
        claim_freq = claim_data.get('claim_frequency', 0)
        if claim_freq >= 3:
            explanations.append(f"🔴 Very high claim frequency: {claim_freq} claims")
            risk_score += 3
        elif claim_freq >= 2:
            explanations.append(f"🟡 High claim frequency: {claim_freq} claims")
            risk_score += 2
        
        # Analyze policy age
        policy_age = claim_data.get('policy_age_days', 365)
        if policy_age < 30:
            explanations.append(f"🔴 Very new policy: only {policy_age} days old")
            risk_score += 3
        elif policy_age < 90:
            explanations.append(f"🟡 New policy: {policy_age} days old")
            risk_score += 2
        
        # Analyze description keywords
        suspicious_count = claim_data.get('suspicious_keyword_count', 0)
        if suspicious_count >= 3:
            explanations.append(f"🔴 Description contains {suspicious_count} suspicious keywords (total, severe, loss, etc.)")
            risk_score += 2
        elif suspicious_count >= 2:
            explanations.append(f"🟡 Description contains {suspicious_count} suspicious keywords")
            risk_score += 1
        
        # Analyze claimant demographics
        claimant_age = claim_data.get('claimant_age', 40)
        if claimant_age < 25:
            explanations.append(f"🟡 Young claimant: {claimant_age} years old (higher risk demographic)")
            risk_score += 1
        
        # Feature importance from model
        if hasattr(self.model, 'feature_names') and hasattr(self.model.classifier, 'feature_importances_'):
            explanations.append("\n📊 Top Contributing Factors:")
            
            # Get feature importance
            importance_dict = dict(zip(self.model.feature_names, self.model.classifier.feature_importances_))
            top_features = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)[:5]
            
            # Map feature indices to values
            feature_values = dict(zip(self.model.feature_names, claim_features))
            
            for feat_name, importance in top_features:
                feat_value = feature_values.get(feat_name, 0)
                explanations.append(f"  • {feat_name}: {feat_value:.2f} (importance: {importance:.3f})")
        
        # Summary
        if not explanations:
            return "✅ No significant risk factors detected. Claim appears normal."
        
        explanations.insert(0, f"\n⚠️ Risk Score: {risk_score}/15")
        return "\n".join(explanations)
    
    def get_shap_values(self, X):
        """Not available without SHAP library"""
        return None