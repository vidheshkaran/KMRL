"""
Data loading functions for KMRL Backend
Handles loading data from CSV files and datasets
"""

import pandas as pd
import numpy as np
import os


def load_comprehensive_datasets():
    """Load and prepare comprehensive CSV datasets for AI optimization"""
    datasets_dir = os.path.join(os.path.dirname(__file__), 'datasets')
    os.makedirs(datasets_dir, exist_ok=True)
    return datasets_dir


def load_stations_data(datasets_dir):
    """Load station data from CSV files"""
    try:
        # Load from metro_stations.csv
        station_df = pd.read_csv(os.path.join(datasets_dir, 'metro_stations.csv'))
        stations = []
        
        for _, row in station_df.iterrows():
            # Parse amenities from the data
            amenities = []
            if row.get('elevators', 0) > 0:
                amenities.append('Elevator')
            if row.get('escalators', 0) > 0:
                amenities.append('Escalator')
            if row.get('parking_capacity', 0) > 0:
                amenities.append('Parking')
            if row.get('commercial_spaces', 0) > 0:
                amenities.append('Shop')
            amenities.append('ATM')  # Assume all stations have ATM
            
            stations.append({
                "id": row['station_id'],
                "name": row['station_name'],
                "coordinates": {"lat": row['latitude'], "lng": row['longitude']},
                "dailyPassengers": int(row['daily_passengers']),
                "platforms": int(row['platforms']),
                "amenities": amenities
            })
        
        return stations
    except Exception as e:
        print(f"Error loading stations data: {e}")
        return []


def load_trains_data(datasets_dir):
    """Load train data from CSV files"""
    try:
        # Load from trainsets_ml_ready.csv
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trains = []
        
        for _, row in trains_df.head(10).iterrows():  # Limit to first 10 for display
            trains.append({
                "id": row['trainset_id'],
                "depot": row['depot'],
                "status": row['operational_status'].lower(),
                "aiScore": float(row['ai_score']),
                "fitnessExpiry": int(row['fitness_days_until_expiry']) if pd.notna(row['fitness_days_until_expiry']) else 0,
                "performance": float(row['operational_reliability_score']),
                "punctuality": 95.0 + np.random.normal(0, 3),  # Simulate punctuality
                "location": {"station": row['depot'], "eta": f"{np.random.randint(1, 10)} min"},
                # Maintenance-related fields
                "age_months": np.random.randint(12, 60),  # Simulate age in months
                "mileage": {
                    "since_maintenance": float(row['mileage_since_maintenance']) if pd.notna(row['mileage_since_maintenance']) else 0,
                    "total_km": float(row['mileage_total_km']) if pd.notna(row['mileage_total_km']) else 0,
                    "component_wear": {
                        "brake": float(row['mileage_brake_wear']) if pd.notna(row['mileage_brake_wear']) else 0,
                        "bogie": float(row['mileage_bogie_wear']) if pd.notna(row['mileage_bogie_wear']) else 0,
                        "hvac": float(row['mileage_hvac_wear']) if pd.notna(row['mileage_hvac_wear']) else 0
                    }
                },
                "job_cards": {
                    "open": int(row['job_cards_open']) if pd.notna(row['job_cards_open']) else 0,
                    "priority": row['job_cards_priority'] if pd.notna(row['job_cards_priority']) else 'Low',
                    "maintenance_type": row['job_cards_maintenance_type'] if pd.notna(row['job_cards_maintenance_type']) else 'Routine'
                },
                "fitness": {
                    "rolling_stock": bool(row['fitness_rolling_stock']) if pd.notna(row['fitness_rolling_stock']) else True,
                    "signalling": bool(row['fitness_signalling']) if pd.notna(row['fitness_signalling']) else True,
                    "telecom": bool(row['fitness_telecom']) if pd.notna(row['fitness_telecom']) else True,
                    "days_until_expiry": int(row['fitness_days_until_expiry']) if pd.notna(row['fitness_days_until_expiry']) else 0
                },
                "recommendation": row['recommendation'] if pd.notna(row['recommendation']) else 'Service'
            })
        
        return trains
    except Exception as e:
        print(f"Error loading trains data: {e}")
        return []
