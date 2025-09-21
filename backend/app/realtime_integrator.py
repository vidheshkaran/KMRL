from datetime import datetime
import numpy as np


class RealTimeDataIntegrator:
    """
    Real-time data integration system for connecting to external systems
    Handles Maximo, IoT sensors, fitness certificates, and branding systems
    """
    
    def __init__(self):
        self.data_sources = {
            'maximo': {'connected': False, 'last_update': None},
            'iot_sensors': {'connected': False, 'last_update': None},
            'fitness_certs': {'connected': False, 'last_update': None},
            'branding_system': {'connected': False, 'last_update': None}
        }
        
    def connect_to_maximo(self, trainsets_df):
        """Simulate connecting to IBM Maximo and updating job card status"""
        updated_count = 0
        trainsets_df = trainsets_df.copy()
        
        for idx, trainset in trainsets_df.iterrows():
            if np.random.random() < 0.3:  # 30% chance of update from Maximo
                # Simulate job card updates
                change = np.random.randint(-1, 2)
                new_count = max(0, trainset['job_cards_open'] + change)
                if new_count != trainset['job_cards_open']:
                    trainsets_df.at[idx, 'job_cards_open'] = new_count
                    updated_count += 1
                    
        self.data_sources['maximo']['last_update'] = datetime.now()
        self.data_sources['maximo']['connected'] = True
        return trainsets_df, updated_count
        
    def connect_to_iot_sensors(self, trainsets_df):
        """Simulate IoT sensor data updates"""
        updated_count = 0
        trainsets_df = trainsets_df.copy()
        
        for idx, trainset in trainsets_df.iterrows():
            if np.random.random() < 0.4:  # 40% chance of sensor update
                # Update component wear based on recent operation
                wear_increase = np.random.uniform(0.1, 2.0)
                
                # Update brake wear
                new_brake_wear = min(100, trainset['mileage_brake_wear'] + wear_increase)
                trainsets_df.at[idx, 'mileage_brake_wear'] = new_brake_wear
                
                # Update bogie wear
                new_bogie_wear = min(100, trainset['mileage_bogie_wear'] + wear_increase)
                trainsets_df.at[idx, 'mileage_bogie_wear'] = new_bogie_wear
                
                # Update HVAC wear
                new_hvac_wear = min(100, trainset['mileage_hvac_wear'] + wear_increase)
                trainsets_df.at[idx, 'mileage_hvac_wear'] = new_hvac_wear
                
                # Update mileage
                daily_km = np.random.randint(50, 300)
                trainsets_df.at[idx, 'mileage_total_km'] += daily_km
                trainsets_df.at[idx, 'mileage_since_maintenance'] += daily_km
                updated_count += 1
                
        self.data_sources['iot_sensors']['last_update'] = datetime.now()
        self.data_sources['iot_sensors']['connected'] = True
        return trainsets_df, updated_count
        
    def connect_to_fitness_db(self, trainsets_df):
        """Simulate fitness certificate database updates"""
        updated_count = 0
        trainsets_df = trainsets_df.copy()
        
        for idx, trainset in trainsets_df.iterrows():
            if np.random.random() < 0.25:  # 25% chance of fitness update
                # Simulate certificate expiry/extension
                if np.random.random() < 0.1:  # 10% chance of expiry
                    department = np.random.choice(['fitness_rolling_stock', 'fitness_signalling', 'fitness_telecom'])
                    trainsets_df.at[idx, department] = False
                    updated_count += 1
                    
                # Simulate certificate renewal
                if np.random.random() < 0.15:
                    for dept in ['fitness_rolling_stock', 'fitness_signalling', 'fitness_telecom']:
                        if not trainset[dept]:
                            trainsets_df.at[idx, dept] = True
                            updated_count += 1
                            
                # Update fitness expiry
                if np.random.random() < 0.2:
                    days_change = np.random.randint(-2, 7)
                    current_expiry = trainset['fitness_days_until_expiry']
                    new_expiry = max(0, current_expiry + days_change)
                    trainsets_df.at[idx, 'fitness_days_until_expiry'] = new_expiry
                    updated_count += 1
                    
        self.data_sources['fitness_certs']['last_update'] = datetime.now()
        self.data_sources['fitness_certs']['connected'] = True
        return trainsets_df, updated_count
        
    def connect_to_branding_system(self, trainsets_df):
        """Simulate branding/advertisement system updates"""
        updated_count = 0
        trainsets_df = trainsets_df.copy()
        
        for idx, trainset in trainsets_df.iterrows():
            if np.random.random() < 0.2:  # 20% chance of branding update
                # Update branding hours required
                hours_change = np.random.randint(-2, 5)
                new_hours = max(0, trainset['branding_hours_required'] + hours_change)
                trainsets_df.at[idx, 'branding_hours_required'] = new_hours
                
                # Update exposure deficit
                deficit_change = np.random.randint(-5, 10)
                new_deficit = max(0, trainset['branding_exposure_deficit'] + deficit_change)
                trainsets_df.at[idx, 'branding_exposure_deficit'] = new_deficit
                updated_count += 1
                
        self.data_sources['branding_system']['last_update'] = datetime.now()
        self.data_sources['branding_system']['connected'] = True
        return trainsets_df, updated_count
        
    def refresh_all_data(self, trainsets_df):
        """Refresh data from all sources"""
        total_updates = 0
        
        # Update from Maximo (job cards)
        trainsets_df, updates = self.connect_to_maximo(trainsets_df)
        total_updates += updates
        
        # Update from IoT sensors (component wear, mileage)
        trainsets_df, updates = self.connect_to_iot_sensors(trainsets_df)
        total_updates += updates
        
        # Update fitness certificates
        trainsets_df, updates = self.connect_to_fitness_db(trainsets_df)
        total_updates += updates
        
        # Update branding system
        trainsets_df, updates = self.connect_to_branding_system(trainsets_df)
        total_updates += updates
        
        return trainsets_df, total_updates
        
    def get_data_source_status(self):
        """Get status of all data sources"""
        return self.data_sources

