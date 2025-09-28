"""
Cleaning Management System
Handles cleaning operations, staff allocation, bay occupancy, and scheduling optimization
"""

import os
import pandas as pd
import random
from datetime import datetime, timedelta
from typing import Dict, List, Any

class CleaningManager:
    """
    Manages cleaning operations for trainsets including staff allocation,
    bay occupancy, equipment status, and scheduling optimization
    """
    
    def __init__(self):
        # Load data from CSV files
        self.trainsets_df = self._load_trainsets_data()
        self.stabling_df = self._load_stabling_data()
        self.conflicts_df = self._load_conflicts_data()
        
        self.cleaning_staff = {
            'total_staff': 15,
            'on_duty': 12,
            'on_break': 2,
            'off_duty': 1,
            'shift_schedule': {
                'morning': {'start': '06:00', 'end': '14:00', 'staff': 8},
                'evening': {'start': '14:00', 'end': '22:00', 'staff': 6},
                'night': {'start': '22:00', 'end': '06:00', 'staff': 1}
            }
        }
        
        self.cleaning_bays = {
            'total_bays': 10,
            'available': 8,
            'occupied': 2,
            'maintenance': 0,
            'bay_details': {}
        }
        
        self.equipment_status = {
            'cleaning_machines': {'total': 8, 'working': 7, 'maintenance': 1},
            'vacuum_systems': {'total': 6, 'working': 6, 'maintenance': 0},
            'water_systems': {'total': 4, 'working': 4, 'maintenance': 0}
        }
        
        self.cleaning_schedule = []
        self.quality_standards = {
            'interior': {'time_min': 30, 'time_max': 60, 'staff_min': 2},
            'exterior': {'time_min': 15, 'time_max': 30, 'staff_min': 1},
            'deep_cleaning': {'time_min': 90, 'time_max': 120, 'staff_min': 3}
        }
    
    def _load_trainsets_data(self) -> pd.DataFrame:
        """Load trainsets data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'trainsets_ml_ready.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def _load_stabling_data(self) -> pd.DataFrame:
        """Load stabling data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'fleet_stabling_data.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def _load_conflicts_data(self) -> pd.DataFrame:
        """Load conflicts data from CSV"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            csv_path = os.path.join(current_dir, 'datasets', 'fleet_stabling_conflicts.csv')
            df = pd.read_csv(csv_path)
            return df
        except FileNotFoundError:
            print(f"Warning: {csv_path} not found, using empty DataFrame")
            return pd.DataFrame()
    
    def get_cleaning_status(self) -> Dict[str, Any]:
        """Get current cleaning status and metrics"""
        return {
            'available_staff': self.cleaning_staff['on_duty'],
            'available_bays': self.cleaning_bays['available'],
            'avg_cleaning_time': self._calculate_avg_cleaning_time(),
            'quality_score': self._calculate_quality_score(),
            'equipment_status': self.equipment_status,
            'staff_distribution': self.cleaning_staff,
            'bay_occupancy': self.cleaning_bays
        }
    
    def get_cleaning_schedule(self) -> List[Dict[str, Any]]:
        """Get current cleaning schedule from CSV data"""
        if not self.cleaning_schedule:
            self._generate_schedule_from_csv()
        
        return self.cleaning_schedule
    
    def get_bay_occupancy(self) -> List[Dict[str, Any]]:
        """Get detailed bay occupancy status from CSV data"""
        bay_data = []
        
        if not self.stabling_df.empty:
            # Use actual CSV data
            for _, row in self.stabling_df.iterrows():
                bay_data.append({
                    'bay': row['bay_number'],
                    'status': row['status'],
                    'train_id': row['trainset_id'],
                    'occupancy_time': f'{random.randint(1, 4)}h {random.randint(0, 59)}m'
                })
        else:
            # Fallback to mock data
            bay_names = [f'S{i:02d}' for i in range(1, 11)]
            for i, bay in enumerate(bay_names):
                if i < self.cleaning_bays['occupied']:
                    status = 'Occupied'
                    train_id = f'KMRL-{i+1:03d}'
                    occupancy_time = f'{random.randint(1, 4)}h {random.randint(0, 59)}m'
                elif i < self.cleaning_bays['occupied'] + self.cleaning_bays['maintenance']:
                    status = 'Maintenance'
                    train_id = None
                    occupancy_time = f'{random.randint(2, 6)}h {random.randint(0, 59)}m'
                else:
                    status = 'Available'
                    train_id = None
                    occupancy_time = '0m'
                
                bay_data.append({
                    'bay': bay,
                    'status': status,
                    'train_id': train_id,
                    'occupancy_time': occupancy_time
                })
        
        return bay_data
    
    def get_resource_management(self) -> Dict[str, Any]:
        """Get resource management data"""
        return {
            'staff_management': self.cleaning_staff,
            'equipment_status': self.equipment_status
        }
    
    def optimize_cleaning_schedule(self, trains_data: List[Dict]) -> Dict[str, Any]:
        """Optimize the cleaning schedule based on train data and available resources"""
        print("Starting cleaning schedule optimization...")
        
        # Filter trains that need cleaning based on CSV data
        trains_needing_cleaning = [
            train for train in trains_data 
            if train.get('cleaning_interior_status') == 'Requires Cleaning' or 
               train.get('cleaning_exterior_status') == 'Requires Cleaning'
        ]
        
        if not trains_needing_cleaning:
            return {'message': 'No trains currently require cleaning.'}
        
        # Simple greedy assignment for demonstration
        optimized_schedule = []
        available_bays = [f'S{i:02d}' for i in range(1, self.cleaning_bays['total_bays'] + 1)]
        available_staff = self.cleaning_staff['on_duty']
        
        for train in trains_needing_cleaning:
            if available_bays and available_staff >= train.get('cleaning_staff_required', 2):
                bay = available_bays.pop(0)
                staff_needed = train.get('cleaning_staff_required', 2)
                cleaning_duration = train.get('cleaning_duration_minutes', 60)
                
                # Deduct staff (simplified)
                available_staff -= staff_needed
                
                optimized_schedule.append({
                    'train_id': train['trainset_id'],
                    'bay': bay,
                    'start_time': '08:00',  # Simplified
                    'end_time': '09:00',    # Simplified
                    'staff': staff_needed,
                    'status': 'Scheduled',
                    'priority': train.get('cleaning_priority', 'Medium'),
                    'quality_score': train.get('cleaning_quality_score', 90)
                })
        
        self.cleaning_schedule = optimized_schedule
        
        return {
            'message': 'Cleaning schedule optimized successfully.',
            'optimized_schedule': optimized_schedule,
            'utilization_rate': len(optimized_schedule) / len(trains_data) * 100,
            'staff_efficiency': (self.cleaning_staff['on_duty'] - available_staff) / self.cleaning_staff['on_duty'] * 100,
            'bay_utilization': (self.cleaning_bays['total_bays'] - len(available_bays)) / self.cleaning_bays['total_bays'] * 100
        }
    
    def _generate_schedule_from_csv(self):
        """Generate cleaning schedule from CSV data"""
        if not self.trainsets_df.empty:
            # Use actual CSV data
            schedule_data = []
            for _, row in self.trainsets_df.iterrows():
                if pd.notna(row.get('cleaning_bay_assigned')):
                    schedule_data.append({
                        'train_id': row['trainset_id'],
                        'bay': row['cleaning_bay_assigned'],
                        'start_time': '06:00',  # Default start time
                        'end_time': f"{6 + (row['cleaning_duration_minutes'] // 60):02d}:{row['cleaning_duration_minutes'] % 60:02d}",
                        'staff': int(row['cleaning_staff_required']),
                        'status': 'Scheduled',
                        'priority': row['cleaning_priority'],
                        'quality_score': row['cleaning_quality_score']
                    })
            self.cleaning_schedule = schedule_data[:10]  # Limit to first 10 entries
        else:
            # Fallback to mock data
            schedule_data = [
                {'train_id': 'KMRL-001', 'bay': 'S01', 'start_time': '06:00', 'end_time': '07:00', 'staff': 2, 'status': 'Completed'},
                {'train_id': 'KMRL-002', 'bay': 'S02', 'start_time': '06:30', 'end_time': '07:30', 'staff': 2, 'status': 'In Progress'},
                {'train_id': 'KMRL-003', 'bay': 'W01', 'start_time': '07:00', 'end_time': '08:00', 'staff': 3, 'status': 'Scheduled'},
                {'train_id': 'KMRL-004', 'bay': 'W02', 'start_time': '07:30', 'end_time': '08:30', 'staff': 2, 'status': 'Scheduled'}
            ]
            self.cleaning_schedule = schedule_data
    
    def _calculate_avg_cleaning_time(self) -> int:
        """Calculate average cleaning time in minutes from CSV data"""
        if not self.trainsets_df.empty and 'cleaning_duration_minutes' in self.trainsets_df.columns:
            return int(self.trainsets_df['cleaning_duration_minutes'].mean())
        return random.randint(35, 55)
    
    def _calculate_quality_score(self) -> int:
        """Calculate overall quality score from CSV data"""
        if not self.trainsets_df.empty and 'cleaning_quality_score' in self.trainsets_df.columns:
            return int(self.trainsets_df['cleaning_quality_score'].mean())
        return random.randint(90, 98)
    
    def _determine_cleaning_type(self, train: Dict) -> str:
        """Determine required cleaning type based on train condition"""
        if train.get('operational_days_since_service', 0) > 7:
            return 'deep_cleaning'
        elif train.get('cleaning_exterior_status') == 'Requires Cleaning':
            return 'exterior'
        else:
            return 'interior'