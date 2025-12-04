import os
from utils.data_generator import generate_sample_claims
from models.fraud_detector import FraudDetector

def main():
    # Create directories
    os.makedirs('data', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    # Generate sample data
    print("Generating sample claims data...")
    df = generate_sample_claims(n_samples=1000, fraud_ratio=0.15)
    df.to_csv('data/claims_data.csv', index=False)
    print(f"✓ Generated {len(df)} claims ({df['is_fraud'].sum()} fraudulent)")
    
    # Train model
    print("\nTraining fraud detection model...")
    detector = FraudDetector()
    detector.train(df)
    
    # Save model
    detector.save_model('models/fraud_detector.joblib')
    
    # Display feature importance
    print("\n=== Feature Importance ===")
    print(detector.get_feature_importance())
    
    print("\n✓ Model training complete!")

if __name__ == "__main__":
    main()