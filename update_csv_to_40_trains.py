#!/usr/bin/env python3
"""
Script to update all CSV files to include 40 trainsets (KMRL-001 to KMRL-040)
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def update_trainsets_ml_ready():
    """Update trainsets_ml_ready.csv to 40 trainsets"""
    print("Updating trainsets_ml_ready.csv...")
    
    # Read existing file
    df = pd.read_csv('backend/app/datasets/trainsets_ml_ready.csv')
    print(f"Current trainsets: {len(df)}")
    
    if len(df) >= 40:
        print("Already has 40+ trainsets")
        return
    
    # Create additional trainsets
    additional_trains = 40 - len(df)
    new_trains = []
    
    depots = ['Kakkanad Depot', 'Petta Depot', 'Aluva Depot', 'Muttom Yard']
    advertisers = ['BSNL', 'Jio', 'Airtel', 'Vodafone', 'Reliance']
    maintenance_types = ['Routine', 'Preventive', 'Corrective', 'Emergency']
    priorities = ['High', 'Medium', 'Low']
    statuses = ['Available', 'Standby', 'Maintenance', 'IBL']
    cleaning_statuses = ['Clean', 'Requires Cleaning']
    
    for i in range(additional_trains):
        train_id = f'KMRL-{len(df) + i + 1:03d}'
        depot = depots[i % len(depots)]
        
        fitness_expires = datetime.now() + timedelta(days=np.random.randint(1, 90))
        mileage_total = np.random.randint(50000, 250000)
        mileage_since_maintenance = np.random.randint(1000, 5000)
        
        new_train = {
            'trainset_id': train_id,
            'depot': depot,
            'fitness_rolling_stock': np.random.choice([True, False], p=[0.9, 0.1]),
            'fitness_signalling': np.random.choice([True, False], p=[0.95, 0.05]),
            'fitness_telecom': np.random.choice([True, False], p=[0.85, 0.15]),
            'fitness_expires_at': fitness_expires.strftime('%Y-%m-%d'),
            'fitness_days_until_expiry': (fitness_expires - datetime.now()).days,
            'job_cards_open': np.random.randint(0, 8),
            'job_cards_priority': np.random.choice(priorities),
            'job_cards_maintenance_type': np.random.choice(maintenance_types),
            'branding_advertiser': np.random.choice(advertisers),
            'branding_contract_value': np.random.randint(100000, 200000),
            'branding_hours_required': np.random.randint(0, 15),
            'branding_exposure_deficit': np.random.randint(0, 50),
            'mileage_total_km': mileage_total,
            'mileage_since_maintenance': mileage_since_maintenance,
            'mileage_brake_wear': np.random.randint(20, 100),
            'mileage_bogie_wear': np.random.randint(20, 100),
            'mileage_hvac_wear': np.random.randint(20, 100),
            'cleaning_interior_status': np.random.choice(cleaning_statuses),
            'cleaning_exterior_status': np.random.choice(cleaning_statuses),
            'cleaning_days_since_clean': np.random.randint(0, 10),
            'operational_status': np.random.choice(statuses),
            'operational_reliability_score': np.random.randint(60, 100),
            'operational_days_since_service': np.random.randint(1, 100),
            'ai_score': np.random.uniform(30, 100),
            'recommendation': np.random.choice(statuses),
            'timestamp': datetime.now().strftime('%Y-%m-%d')
        }
        new_trains.append(new_train)
    
    # Add new trains
    new_df = pd.DataFrame(new_trains)
    expanded_df = pd.concat([df, new_df], ignore_index=True)
    expanded_df.to_csv('backend/app/datasets/trainsets_ml_ready.csv', index=False)
    print(f"✅ Expanded trainsets_ml_ready.csv to {len(expanded_df)} trainsets")

def update_fleet_stabling_data():
    """Update fleet_stabling_data.csv to 40 trainsets"""
    print("Updating fleet_stabling_data.csv...")
    
    # Create 40 trainsets with KMRL-001 to KMRL-040 format
    new_rows = []
    depots = ['Kakkanad Depot', 'Petta Depot', 'Aluva Depot', 'Muttom Yard']
    statuses = ['Service', 'Standby', 'Maintenance']
    lines = ['Line 1', 'Line 2']
    
    for i in range(40):
        train_id = f'KMRL-{i+1:03d}'
        depot = depots[i % len(depots)]
        bay_number = f'A{i+1:02d}'
        
        last_maintenance = datetime.now() - timedelta(days=np.random.randint(30, 90))
        next_maintenance = last_maintenance + timedelta(days=90)
        
        new_row = {
            'trainset_id': train_id,
            'bay_number': bay_number,
            'status': np.random.choice(statuses),
            'depot': depot,
            'line': np.random.choice(lines),
            'last_maintenance': last_maintenance.strftime('%Y-%m-%d'),
            'next_maintenance': next_maintenance.strftime('%Y-%m-%d'),
            'operational_hours': np.random.randint(800, 1500),
            'energy_efficiency': round(np.random.uniform(0.8, 0.95), 2),
            'passenger_capacity': 1200,
            'conflict_status': 'No',
            'notes': f'Ready for service - {train_id}'
        }
        new_rows.append(new_row)
    
    # Create new dataframe
    new_df = pd.DataFrame(new_rows)
    new_df.to_csv('backend/app/datasets/fleet_stabling_data.csv', index=False)
    print(f"✅ Updated fleet_stabling_data.csv to {len(new_df)} rows")

def update_fleet_stabling_conflicts():
    """Update fleet_stabling_conflicts.csv to 40 trainsets"""
    print("Updating fleet_stabling_conflicts.csv...")
    
    # Create conflict data for 40 trainsets
    conflicts = []
    
    for i in range(40):
        train_id = f'KMRL-{i+1:03d}'
        
        # Only some trainsets have conflicts
        if np.random.random() < 0.3:  # 30% chance of conflict
            conflict_types = ['Maintenance Overlap', 'Cleaning Schedule', 'Bay Assignment']
            conflict = {
                'trainset_id': train_id,
                'conflict_type': np.random.choice(conflict_types),
                'conflict_start': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'conflict_end': (datetime.now() + timedelta(hours=np.random.randint(2, 8))).strftime('%Y-%m-%d %H:%M:%S'),
                'severity': np.random.choice(['Low', 'Medium', 'High']),
                'resolution_status': np.random.choice(['Open', 'In Progress', 'Resolved']),
                'assigned_technician': f'Tech-{np.random.randint(1, 10):02d}',
                'notes': f'Conflict detected for {train_id}'
            }
            conflicts.append(conflict)
    
    if conflicts:
        conflicts_df = pd.DataFrame(conflicts)
        conflicts_df.to_csv('backend/app/datasets/fleet_stabling_conflicts.csv', index=False)
        print(f"✅ Updated fleet_stabling_conflicts.csv to {len(conflicts_df)} conflicts")
    else:
        # Create empty file with headers
        empty_df = pd.DataFrame(columns=['trainset_id', 'conflict_type', 'conflict_start', 'conflict_end', 
                                       'severity', 'resolution_status', 'assigned_technician', 'notes'])
        empty_df.to_csv('backend/app/datasets/fleet_stabling_conflicts.csv', index=False)
        print("✅ Created empty fleet_stabling_conflicts.csv")

def update_fleet_maintenance_schedule():
    """Update fleet_maintenance_schedule.csv to 40 trainsets"""
    print("Updating fleet_maintenance_schedule.csv...")
    
    maintenance_schedule = []
    
    for i in range(40):
        train_id = f'KMRL-{i+1:03d}'
        
        # Generate maintenance schedule
        maintenance_types = ['Routine', 'Preventive', 'Corrective', 'Emergency']
        statuses = ['Scheduled', 'In Progress', 'Completed', 'Cancelled']
        
        # Each train can have multiple maintenance entries
        num_maintenance = np.random.randint(1, 4)
        
        for j in range(num_maintenance):
            start_date = datetime.now() + timedelta(days=np.random.randint(-30, 60))
            duration_hours = np.random.randint(2, 24)
            end_date = start_date + timedelta(hours=duration_hours)
            
            maintenance = {
                'trainset_id': train_id,
                'maintenance_type': np.random.choice(maintenance_types),
                'scheduled_start': start_date.strftime('%Y-%m-%d %H:%M:%S'),
                'scheduled_end': end_date.strftime('%Y-%m-%d %H:%M:%S'),
                'status': np.random.choice(statuses),
                'assigned_technician': f'Tech-{np.random.randint(1, 10):02d}',
                'estimated_cost': np.random.randint(5000, 50000),
                'priority': np.random.choice(['Low', 'Medium', 'High', 'Critical']),
                'description': f'{np.random.choice(maintenance_types)} maintenance for {train_id}',
                'parts_required': np.random.choice(['Yes', 'No']),
                'notes': f'Maintenance entry {j+1} for {train_id}'
            }
            maintenance_schedule.append(maintenance)
    
    maintenance_df = pd.DataFrame(maintenance_schedule)
    maintenance_df.to_csv('backend/app/datasets/fleet_maintenance_schedule.csv', index=False)
    print(f"✅ Updated fleet_maintenance_schedule.csv to {len(maintenance_df)} entries")

def main():
    """Main function to update all CSV files"""
    print("🚆 Updating all CSV files to 40 trainsets (KMRL-001 to KMRL-040)")
    print("=" * 60)
    
    try:
        update_trainsets_ml_ready()
        update_fleet_stabling_data()
        update_fleet_stabling_conflicts()
        update_fleet_maintenance_schedule()
        
        print("=" * 60)
        print("✅ All CSV files successfully updated to 40 trainsets!")
        print("📊 Files updated:")
        print("   - trainsets_ml_ready.csv")
        print("   - fleet_stabling_data.csv")
        print("   - fleet_stabling_conflicts.csv")
        print("   - fleet_maintenance_schedule.csv")
        
    except Exception as e:
        print(f"❌ Error updating CSV files: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
