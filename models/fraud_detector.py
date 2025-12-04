import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
import joblib
import warnings
warnings.filterwarnings('ignore')

class FraudDetector:
    def __init__(self):
        self.rf_model = None
        self.iso_forest = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.feature_names = []
        
    def preprocess_data(self, df, is_training=True):
        """Preprocess the data for model training/prediction"""
        df = df.copy()
        
        # Create derived features
        df['repair_claim_ratio'] = df['repair_cost'] / (df['claim_amount'] + 1)
        df['age_amount_ratio'] = df['claimant_age'] / (df['claim_amount'] + 1)
        df['policy_age_risk'] = (df['policy_age_days'] < 90).astype(int)
        df['high_frequency'] = (df['claim_frequency'] > 2).astype(int)
        
        # Encode categorical variables
        categorical_cols = ['claim_type']
        for col in categorical_cols:
            if col in df.columns:
                if is_training:
                    le = LabelEncoder()
                    df[col + '_encoded'] = le.fit_transform(df[col])
                    self.label_encoders[col] = le
                else:
                    if col in self.label_encoders:
                        le = self.label_encoders[col]
                        # Handle unseen categories
                        df[col + '_encoded'] = df[col].map(
                            lambda x: le.transform([x])[0] if x in le.classes_ else -1
                        )
                    else:
                        df[col + '_encoded'] = 0
        
        # Select features for model
        feature_cols = [
            'claim_amount', 'repair_cost', 'claim_frequency',
            'claimant_age', 'vehicle_age', 'policy_age_days',
            'repair_claim_ratio', 'age_amount_ratio',
            'policy_age_risk', 'high_frequency'
        ]
        
        # Add encoded categorical columns
        for col in categorical_cols:
            if col + '_encoded' in df.columns:
                feature_cols.append(col + '_encoded')
        
        # Store feature names
        if is_training:
            self.feature_names = feature_cols
        
        # Select and scale features
        X = df[feature_cols]
        
        if is_training:
            X_scaled = self.scaler.fit_transform(X)
        else:
            X_scaled = self.scaler.transform(X)
        
        return pd.DataFrame(X_scaled, columns=feature_cols)
    
    def train(self, df):
        """Train the fraud detection models"""
        # Preprocess data
        X = self.preprocess_data(df, is_training=True)
        y = df['is_fraud']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train Random Forest
        self.rf_model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        self.rf_model.fit(X_train, y_train)
        
        # Train Isolation Forest for anomaly detection
        self.iso_forest = IsolationForest(
            contamination=0.1,
            random_state=42
        )
        self.iso_forest.fit(X_train)
        
        # Calculate and print metrics
        from sklearn.metrics import classification_report
        y_pred = self.rf_model.predict(X_test)
        print("\n=== Model Performance ===")
        print(classification_report(y_test, y_pred))
        
        return self
    
    def predict(self, df):
        """Make predictions on new data"""
        X = self.preprocess_data(df, is_training=False)
        
        # Get predictions from both models
        fraud_proba = self.rf_model.predict_proba(X)[:, 1]
        anomaly_scores = self.iso_forest.decision_function(X)
        
        # Normalize anomaly scores to 0-1 range
        anomaly_scores_norm = (anomaly_scores - anomaly_scores.min()) / (anomaly_scores.max() - anomaly_scores.min())
        anomaly_scores_norm = 1 - anomaly_scores_norm  # Invert so higher = more anomalous
        
        # Combine scores (weighted average)
        combined_score = 0.7 * fraud_proba + 0.3 * anomaly_scores_norm
        
        # Determine risk levels
        risk_levels = []
        for score in combined_score:
            if score > 0.7:
                risk_levels.append('High')
            elif score > 0.4:
                risk_levels.append('Medium')
            else:
                risk_levels.append('Low')
        
        return {
            'fraud_probability': fraud_proba,
            'anomaly_score': anomaly_scores_norm,
            'combined_score': combined_score,
            'risk_level': risk_levels
        }
    
    def get_feature_importance(self):
        """Get feature importance from Random Forest model"""
        if self.rf_model is None:
            return pd.DataFrame()
        
        importance = pd.DataFrame({
            'feature': self.feature_names,
            'importance': self.rf_model.feature_importances_
        })
        
        return importance.sort_values('importance', ascending=False)
    
    def save_model(self, filepath):
        """Save all model components"""
        model_data = {
            'rf_model': self.rf_model,
            'iso_forest': self.iso_forest,
            'scaler': self.scaler,
            'label_encoders': self.label_encoders,
            'feature_names': self.feature_names
        }
        joblib.dump(model_data, filepath)
        print(f"✓ Model saved to {filepath}")
    
    def load_model(self, filepath):
        """Load all model components"""
        model_data = joblib.load(filepath)
        self.rf_model = model_data['rf_model']
        self.iso_forest = model_data['iso_forest']
        self.scaler = model_data['scaler']
        self.label_encoders = model_data['label_encoders']
        self.feature_names = model_data['feature_names']
        print(f"✓ Model loaded from {filepath}")
        return self