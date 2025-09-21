#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(__file__))

from predictive_model import PredictiveMaintenanceModel

# Test the fallback prediction
model = PredictiveMaintenanceModel()

# Create a test trainset
test_train = {
    'id': 'TEST-001',
    'mileage': {
        'total_km': 100000,
        'since_maintenance': 5000,
        'component_wear': {
            'brake': 50.0,
            'bogie': 45.0,
            'hvac': 55.0
        }
    },
    'job_cards': {
        'open': 2
    },
    'age_months': 24
}

# Test fallback prediction
prediction = model._fallback_prediction(test_train)
print("Fallback prediction result:")
print(f"Risk Score: {prediction['risk_score']}")
print(f"Severity: {prediction['severity_level']}")
print(f"Priority: {prediction['priority']}")
print(f"Action: {prediction['recommended_action']}")
print(f"Cost: {prediction['predicted_cost']}")
print(f"Days until maintenance: {prediction['days_until_maintenance']}")
