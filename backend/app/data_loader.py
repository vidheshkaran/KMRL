"""
Data loading functions for KMRL Backend
Handles loading data from CSV files and datasets
"""

import pandas as pd
import numpy as np
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)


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
        
        for _, row in trains_df.iterrows():  # Load all trains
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


def load_historical_analytics(datasets_dir: str, period: str = 'month') -> Dict[str, Any]:
    """Load historical analytics data based on period"""
    try:
        csv_path = os.path.join(datasets_dir, 'analytics_historical.csv')
        if not os.path.exists(csv_path):
            logger.warning(f"Analytics historical CSV not found at {csv_path}")
            return {}
        
        df = pd.read_csv(csv_path)
        df['date'] = pd.to_datetime(df['date'])
        
        # Get actual train count from trainsets_ml_ready.csv
        trainsets_path = os.path.join(datasets_dir, 'trainsets_ml_ready.csv')
        actual_train_count = 40  # Default fallback for 40-train fleet
        if os.path.exists(trainsets_path):
            trainsets_df = pd.read_csv(trainsets_path)
            actual_train_count = len(trainsets_df)
        
        # Filter data based on period (using relative data from CSV)
        if period == 'today':
            # Get most recent day's data
            filtered_df = df.tail(1)
        elif period == 'week':
            # Get last 7 days of data
            filtered_df = df.tail(7)
        elif period == 'month':
            # Get last 30 days of data (or all data if less than 30)
            filtered_df = df.tail(30) if len(df) >= 30 else df
        elif period == 'year':
            # Get all available data for yearly view
            filtered_df = df
        else:
            # Default to month
            filtered_df = df.tail(30) if len(df) >= 30 else df
        
        if filtered_df.empty:
            logger.warning(f"No data found for period: {period}")
            return {}
        
        # Calculate aggregated metrics
        analytics_data = {
            'total_trains': actual_train_count,
            'service_ready': int(filtered_df['service_ready'].mean()),
            'standby': int(filtered_df['standby'].mean()),
            'maintenance': int(filtered_df['maintenance'].mean()),
            'availability_rate': float(filtered_df['availability_rate'].mean()),
            'avg_ai_score': float(filtered_df['avg_ai_score'].mean()),
            'avg_reliability': float(filtered_df['avg_reliability'].mean()),
            'iot_sensors': int(filtered_df['iot_sensors'].mean()),
            'data_points': int(filtered_df['data_points'].mean()),
            'performance_trends': {
                'uptime': filtered_df['uptime_avg'].tolist()[-7:],  # Last 7 days
                'efficiency': filtered_df['efficiency_avg'].tolist()[-7:],
                'punctuality': filtered_df['punctuality_avg'].tolist()[-7:]
            },
            'period_info': {
                'selected': period,
                'data_points': len(filtered_df),
                'date_range': {
                    'start': filtered_df['date'].min().strftime('%Y-%m-%d'),
                    'end': filtered_df['date'].max().strftime('%Y-%m-%d')
                }
            },
            'advanced_metrics': {
                'avg_energy_consumption': float(filtered_df['energy_consumption'].mean()),
                'avg_passenger_satisfaction': float(filtered_df['passenger_satisfaction'].mean()),
                'total_revenue': float(filtered_df['revenue_generated'].sum()),
                'total_maintenance_cost': float(filtered_df['maintenance_cost'].sum()),
                'avg_alerts_per_day': float(filtered_df['alerts_count'].mean()),
                'critical_alerts_count': int(filtered_df['critical_alerts'].sum()),
                'resolved_alerts_count': int(filtered_df['resolved_alerts'].sum())
            }
        }
        
        logger.info(f"Loaded analytics data for period '{period}' with {len(filtered_df)} data points")
        logger.info(f"Sample data - availability_rate: {analytics_data.get('availability_rate', 'N/A')}, service_ready: {analytics_data.get('service_ready', 'N/A')}")
        return analytics_data
        
    except Exception as e:
        logger.error(f"Error loading historical analytics: {e}")
        return {}
