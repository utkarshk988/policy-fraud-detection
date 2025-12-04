# utils/data_generator.py
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

def generate_sample_claims(n_samples=1000, fraud_ratio=0.15):
    """Generate sample insurance claims data"""
    np.random.seed(42)
    random.seed(42)
    
    n_fraud = int(n_samples * fraud_ratio)
    n_normal = n_samples - n_fraud
    
    claims = []
    
    # Generate normal claims
    for i in range(n_normal):
        claim = {
            'claim_id': f'CLM{str(i+1).zfill(6)}',
            'claim_amount': np.random.lognormal(8, 1.5),
            'repair_cost': None,
            'claim_frequency': np.random.poisson(1),
            'claimant_age': np.random.normal(45, 15),
            'vehicle_age': np.random.exponential(5),
            'policy_age_days': np.random.exponential(500),
            'claim_type': np.random.choice(['Collision', 'Theft', 'Fire', 'Other']),
            'is_fraud': 0
        }
        
        # Repair cost is typically 60-90% of claim amount for normal claims
        claim['repair_cost'] = claim['claim_amount'] * np.random.uniform(0.6, 0.9)
        
        # Ensure positive values
        claim['claimant_age'] = max(18, min(80, claim['claimant_age']))
        claim['vehicle_age'] = max(0, min(20, claim['vehicle_age']))
        claim['policy_age_days'] = max(1, claim['policy_age_days'])
        claim['claim_frequency'] = max(0, min(5, claim['claim_frequency']))
        
        claims.append(claim)
    
    # Generate fraudulent claims
    for i in range(n_fraud):
        claim = {
            'claim_id': f'CLM{str(n_normal+i+1).zfill(6)}',
            'claim_amount': np.random.lognormal(9, 1.5),  # Higher amounts
            'repair_cost': None,
            'claim_frequency': np.random.poisson(3),  # More frequent
            'claimant_age': np.random.normal(35, 10),  # Younger
            'vehicle_age': np.random.exponential(3),  # Newer vehicles
            'policy_age_days': np.random.exponential(60),  # Newer policies
            'claim_type': np.random.choice(['Collision', 'Theft', 'Fire', 'Other']),
            'is_fraud': 1
        }
        
        # Repair cost is typically 85-99% of claim amount for fraud
        claim['repair_cost'] = claim['claim_amount'] * np.random.uniform(0.85, 0.99)
        
        # Ensure positive values
        claim['claimant_age'] = max(18, min(80, claim['claimant_age']))
        claim['vehicle_age'] = max(0, min(20, claim['vehicle_age']))
        claim['policy_age_days'] = max(1, claim['policy_age_days'])
        claim['claim_frequency'] = max(0, min(10, claim['claim_frequency']))
        
        claims.append(claim)
    
    # Create DataFrame
    df = pd.DataFrame(claims)
    
    # Add claim dates
    base_date = datetime.now()
    df['claim_date'] = [base_date - timedelta(days=random.randint(0, 365)) 
                        for _ in range(len(df))]
    df['claim_date'] = df['claim_date'].dt.strftime('%Y-%m-%d')
    
    # Add descriptions
    descriptions = [
        "Vehicle collision at intersection, significant front-end damage",
        "Rear-end collision on highway, bumper and trunk damage",
        "Parking lot incident, minor scratches and dents",
        "Vehicle theft, recovered with damage",
        "Fire damage in engine compartment",
        "Weather-related damage, hail and wind",
        "Single vehicle accident, side panel damage",
        "Hit and run incident while parked",
    ]
    
    df['description'] = [random.choice(descriptions) for _ in range(len(df))]
    
    # Shuffle the DataFrame
    df = df.sample(frac=1).reset_index(drop=True)
    
    return df