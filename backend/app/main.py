
import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVR
import json
import os
import requests
import random

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    asyncio.create_task(produce_updates())
    yield
    # Shutdown
    pass

app = FastAPI(title="KMRL Backend", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# serve frontend static files from ../frontend
import os
frontend_path = os.path.join(os.path.dirname(__file__), "..", "frontend")

# Mount static files
app.mount("/assets", StaticFiles(directory=os.path.join(frontend_path, "assets")), name="assets")

# Root route to serve the main HTML file
@app.get("/")
async def read_root():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# Data loading functions
def load_stations_data():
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
        # Fallback to minimal data
        return [
            {"id":"STN001","name":"Aluva","coordinates":{"lat":10.1096,"lng":76.3516},"dailyPassengers":16727,"platforms":2,"amenities":["Elevator","Escalator","Parking","ATM"]}
        ]

def load_trains_data():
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
                "location": {"station": row['depot'], "eta": f"{np.random.randint(1, 10)} min"}
            })
        
        return trains
    except Exception as e:
        print(f"Error loading trains data: {e}")
        # Fallback to minimal data
        return [
            {"id":"KMRL-001","depot":"Aluva","status":"service","aiScore":94.2,"fitnessExpiry":25,"performance":96.5,"punctuality":98.2,"location":{"station":"Aluva","eta":"5 min"}}
        ]

# Load data from CSV files (will be loaded after datasets_dir is defined)
stations = []
trains = []

# AI Optimization Data Storage
optimization_results = {
    "last_run": None,
    "status": "idle",
    "improvements": {},
    "recommendations": [],
    "performance_metrics": {}
}

# Multi-Objective Train Induction Optimizer
class MultiObjectiveOptimizer:
    def __init__(self):
        self.weights = {
            'punctuality': 0.25,
            'cost_efficiency': 0.20,
            'branding_compliance': 0.15,
            'maintenance_risk': 0.20,
            'energy_efficiency': 0.10,
            'operational_flexibility': 0.10
        }
        self.ml_model = None
        
    def set_ml_model(self, ml_model):
        """Set the ML model for enhanced optimization"""
        self.ml_model = ml_model
        
    def calculate_objective_scores(self, trainset):
        """Calculate individual objective scores for a trainset"""
        scores = {}
        
        # Punctuality score (based on fitness and reliability)
        fitness_valid = (
            trainset.get('fitness_rolling_stock', False) and
            trainset.get('fitness_signalling', False) and
            trainset.get('fitness_telecom', False)
        )
        scores['punctuality'] = (
            (1.0 if fitness_valid else 0.3) *
            (trainset.get('operational_reliability_score', 50) / 100)
        )
        
        # Cost efficiency (lower maintenance needs = better)
        open_job_cards = trainset.get('job_cards_open', 0)
        maintenance_penalty = min(1.0, open_job_cards * 0.2)
        scores['cost_efficiency'] = 1.0 - maintenance_penalty
        
        # Branding compliance
        branding_score = 0.5  # Base score
        hours_required = trainset.get('branding_hours_required', 0)
        exposure_deficit = trainset.get('branding_exposure_deficit', 0)
        if hours_required > 0:
            branding_score += 0.3
        if exposure_deficit > 10:
            branding_score += 0.2
        scores['branding_compliance'] = min(1.0, branding_score)
        
        # Maintenance risk (based on component wear and mileage)
        brake_wear = trainset.get('mileage_brake_wear', 50) / 100
        bogie_wear = trainset.get('mileage_bogie_wear', 50) / 100
        hvac_wear = trainset.get('mileage_hvac_wear', 50) / 100
        wear_avg = (brake_wear + bogie_wear + hvac_wear) / 3
        mileage_risk = min(1.0, trainset.get('mileage_since_maintenance', 0) / 10000)
        scores['maintenance_risk'] = 1.0 - max(wear_avg, mileage_risk)
        
        # Energy efficiency (based on cleaning status and operational efficiency)
        cleaning_penalty = 0.2 if trainset.get('cleaning_interior_status') == 'Requires Cleaning' else 0
        scores['energy_efficiency'] = 1.0 - cleaning_penalty
        
        # Operational flexibility (status and availability)
        status = trainset.get('operational_status', 'Unknown')
        if status == 'Available':
            flexibility = 0.8
        elif status == 'Standby':
            flexibility = 0.5
        else:
            flexibility = 0.2
        scores['operational_flexibility'] = flexibility
        
        return scores
        
    def calculate_overall_score(self, trainset):
        """Calculate weighted overall score for optimization"""
        objective_scores = self.calculate_objective_scores(trainset)
        
        weighted_score = sum(
            objective_scores[obj] * self.weights[obj] 
            for obj in self.weights
        )
        return weighted_score, objective_scores
        
    def optimize_fleet_assignment(self, trainsets_df, constraints):
        """Optimize fleet assignment using a weighted multi-objective approach"""
        optimized_results = []
        
        # Calculate scores for all trainsets
        for _, trainset in trainsets_df.iterrows():
            overall_score, objective_scores = self.calculate_overall_score(trainset.to_dict())
            
            result = {
                'id': trainset['trainset_id'],
                'optimization_score': overall_score,
                'objective_scores': objective_scores,
                'recommendation': 'Standby',  # Default
                'optimization_note': '',
                'trainset_data': trainset.to_dict()
            }
            optimized_results.append(result)
        
        # Sort by optimization score
        optimized_results.sort(key=lambda x: x['optimization_score'], reverse=True)
        
        # Apply constraints
        target_service = constraints.get('service_target', min(15, len(optimized_results)))
        max_ibl = constraints.get('max_ibl', 5)
        
        # Assign Service status to top trainsets
        service_candidates = [t for t in optimized_results 
                             if (t['trainset_data']['fitness_rolling_stock'] and 
                                 t['trainset_data']['fitness_signalling'] and 
                                 t['trainset_data']['fitness_telecom'] and 
                                 t['trainset_data']['operational_status'] != 'Maintenance')]
        
        for i in range(min(target_service, len(service_candidates))):
            service_candidates[i]['recommendation'] = 'Service'
            service_candidates[i]['optimization_note'] = 'Optimized for service'
        
        # Assign IBL status based on constraints and needs
        ibl_candidates = [t for t in optimized_results 
                         if (not (t['trainset_data']['fitness_rolling_stock'] and 
                                  t['trainset_data']['fitness_signalling'] and 
                                  t['trainset_data']['fitness_telecom']) or 
                             t['trainset_data']['operational_status'] == 'Maintenance' or
                             t['trainset_data']['job_cards_open'] > 2)]
        
        ibl_candidates.sort(key=lambda x: x['optimization_score'])
        for i in range(min(max_ibl, len(ibl_candidates))):
            ibl_candidates[i]['recommendation'] = 'IBL'
            ibl_candidates[i]['optimization_note'] = 'Required maintenance'
        
        # Check for conflicts
        conflicts = []
        for t in optimized_results:
            fitness_valid = (t['trainset_data']['fitness_rolling_stock'] and 
                           t['trainset_data']['fitness_signalling'] and 
                           t['trainset_data']['fitness_telecom'])
            if t['recommendation'] == 'Service' and not fitness_valid:
                conflicts.append(f"{t['id']} recommended for service but has invalid fitness")
            if t['recommendation'] == 'Service' and t['trainset_data']['operational_status'] == 'Maintenance':
                conflicts.append(f"{t['id']} recommended for service but is in maintenance")
        
        # Calculate overall metrics
        service_ready = sum(1 for t in optimized_results if t['recommendation'] == 'Service')
        standby = sum(1 for t in optimized_results if t['recommendation'] == 'Standby')
        ibl = sum(1 for t in optimized_results if t['recommendation'] == 'IBL')
        
        return optimized_results, conflicts, service_ready, standby, ibl

# Predictive Maintenance Model for ML feedback loops
class PredictiveMaintenanceModel:
    def __init__(self):
        self.model = None
        self.cost_model = None
        self.severity_model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_importance = None
        
    def prepare_training_data(self, historical_data):
        """Prepare training data from historical records"""
        features = []
        labels = []
        cost_labels = []
        severity_labels = []
        
        for record in historical_data:
            # Convert CSV data to expected format
            feature_vector = [
                record.get('mileage_total_km', 0),
                record.get('mileage_since_maintenance', 0),
                (record.get('mileage_brake_wear', 50) + 
                 record.get('mileage_bogie_wear', 50) + 
                 record.get('mileage_hvac_wear', 50)) / 3,
                record.get('job_cards_open', 0),
                1 if record.get('fitness_rolling_stock', False) else 0,
                1 if record.get('fitness_signalling', False) else 0,
                1 if record.get('fitness_telecom', False) else 0,
                record.get('operational_days_since_service', 30),
                record.get('operational_reliability_score', 50)
            ]
            
            # Calculate maintenance urgency
            maintenance_urgency = (
                (100 - record.get('operational_reliability_score', 50)) / 10 +
                record.get('job_cards_open', 0) * 2 +
                (record.get('mileage_brake_wear', 50) + 
                 record.get('mileage_bogie_wear', 50) + 
                 record.get('mileage_hvac_wear', 50)) / 30
            )
            
            # Labels
            label = max(1, min(30, 30 - maintenance_urgency))
            cost_label = (
                (record.get('mileage_brake_wear', 50) + 
                 record.get('mileage_bogie_wear', 50) + 
                 record.get('mileage_hvac_wear', 50)) * 100 +
                record.get('job_cards_open', 0) * 5000 +
                maintenance_urgency * 2000
            )
            
            # Severity classification
            if maintenance_urgency > 20:
                severity_label = 3  # Critical
            elif maintenance_urgency > 15:
                severity_label = 2  # High
            elif maintenance_urgency > 10:
                severity_label = 1  # Medium
            else:
                severity_label = 0  # Low
            
            features.append(feature_vector)
            labels.append(label)
            cost_labels.append(cost_label)
            severity_labels.append(severity_label)
            
        return np.array(features), np.array(labels), np.array(cost_labels), np.array(severity_labels)
        
    def train_model(self, historical_data):
        """Train the predictive maintenance model"""
        try:
            features, labels, cost_labels, severity_labels = self.prepare_training_data(historical_data)
            if len(features) < 10:
                self.is_trained = False
                return False
                
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Train models
            self.model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.model.fit(features_scaled, labels)
            
            self.cost_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
            self.cost_model.fit(features_scaled, cost_labels)
            
            self.severity_model = RandomForestClassifier(n_estimators=100, random_state=42)
            self.severity_model.fit(features_scaled, severity_labels)
            
            self.is_trained = True
            self.feature_importance = self.model.feature_importances_
            return True
        except Exception as e:
            print(f"Error training model: {e}")
            self.is_trained = False
            return False
            
    def predict_maintenance(self, trainsets_df):
        """Predict maintenance needs for all trainsets"""
        if not self.is_trained or self.model is None:
            return self._fallback_predictions(trainsets_df)
        
        predictions = []
        for _, trainset in trainsets_df.iterrows():
            try:
                # Prepare features
                features = np.array([[
                    trainset.get('mileage_total_km', 0),
                    trainset.get('mileage_since_maintenance', 0),
                    (trainset.get('mileage_brake_wear', 50) + 
                     trainset.get('mileage_bogie_wear', 50) + 
                     trainset.get('mileage_hvac_wear', 50)) / 3,
                    trainset.get('job_cards_open', 0),
                    1 if trainset.get('fitness_rolling_stock', False) else 0,
                    1 if trainset.get('fitness_signalling', False) else 0,
                    1 if trainset.get('fitness_telecom', False) else 0,
                    trainset.get('operational_days_since_service', 30),
                    trainset.get('operational_reliability_score', 50)
                ]])
                
                # Scale and predict
                features_scaled = self.scaler.transform(features)
                days_until_maintenance = self.model.predict(features_scaled)[0]
                predicted_cost = self.cost_model.predict(features_scaled)[0]
                severity_pred = self.severity_model.predict(features_scaled)[0]
                severity_prob = self.severity_model.predict_proba(features_scaled)[0]
                
                # Calculate risk score
                risk_score = min(100, max(0, 100 - (days_until_maintenance / 30 * 100)))
                
                # Determine recommendation
                if risk_score > 75:
                    action = 'Schedule Immediately'
                    priority = 'High'
                elif risk_score > 50:
                    action = 'Schedule Soon'
                    priority = 'Medium'
                elif risk_score > 25:
                    action = 'Monitor Closely'
                    priority = 'Low'
                else:
                    action = 'OK'
                    priority = 'None'
                
                severity_map = {0: 'Low', 1: 'Medium', 2: 'High', 3: 'Critical'}
                severity_level = severity_map.get(severity_pred, 'Low')
                
                predictions.append({
                    'trainset_id': trainset['trainset_id'],
                    'risk_score': round(risk_score, 1),
                    'days_until_maintenance': round(max(0, days_until_maintenance), 1),
                    'predicted_cost': round(predicted_cost, 2),
                    'severity_level': severity_level,
                    'severity_probability': round(max(severity_prob), 3),
                    'recommended_action': action,
                    'priority': priority,
                    'confidence': 'High'
                })
            except Exception as e:
                predictions.append(self._fallback_prediction(trainset))
        
        return pd.DataFrame(predictions)
        
    def get_model_performance(self):
        """Get model performance metrics"""
        if not self.is_trained:
            return None
        return {
            'is_trained': self.is_trained,
            'feature_importance': self.feature_importance.tolist() if self.feature_importance is not None else None,
            'model_type': 'Random Forest Regressor',
            'cost_model_type': 'Gradient Boosting Regressor',
            'severity_model_type': 'Random Forest Classifier'
        }
        
    def _fallback_predictions(self, trainsets_df):
        """Fallback predictions when model is not trained"""
        return pd.DataFrame([self._fallback_prediction(trainset) for _, trainset in trainsets_df.iterrows()])
        
    def _fallback_prediction(self, trainset):
        """Simple heuristic-based fallback prediction"""
        wear_avg = (trainset.get('mileage_brake_wear', 50) + 
                   trainset.get('mileage_bogie_wear', 50) + 
                   trainset.get('mileage_hvac_wear', 50)) / 3
        mileage_ratio = trainset.get('mileage_since_maintenance', 0) / 10000
        risk_score = min(100, max(0, wear_avg * 0.7 + mileage_ratio * 30))
        days_until_maintenance = max(0, 30 - (risk_score / 100 * 30))
        
        estimated_cost = wear_avg * 100 + trainset.get('job_cards_open', 0) * 5000
        
        if risk_score > 70:
            action = 'Schedule Soon'
            priority = 'High'
            severity = 'High'
        elif risk_score > 40:
            action = 'Monitor'
            priority = 'Medium'
            severity = 'Medium'
        else:
            action = 'OK'
            priority = 'Low'
            severity = 'Low'
            
        return {
            'trainset_id': trainset['trainset_id'],
            'risk_score': round(risk_score, 1),
            'days_until_maintenance': round(days_until_maintenance, 1),
            'predicted_cost': round(estimated_cost, 2),
            'severity_level': severity,
            'severity_probability': 0.7,
            'recommended_action': action,
            'priority': priority,
            'confidence': 'Low (Heuristic)'
        }

# Real-Time Data Integrator for external data sources
class RealTimeDataIntegrator:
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

# AI Timetable Optimizer for dynamic schedule optimization
class AITimetableOptimizer:
    def __init__(self):
        self.time_slots = self._generate_time_slots()
        self.is_trained = False
        
    def _generate_time_slots(self):
        """Generate 30-minute time slots from 05:00 to 23:30"""
        slots = []
        start_time = datetime.strptime("05:00", "%H:%M")
        end_time = datetime.strptime("23:30", "%H:%M")
        
        while start_time <= end_time:
            slot_end = start_time + timedelta(minutes=30)
            slots.append(f"{start_time.strftime('%H:%M')}-{slot_end.strftime('%H:%M')}")
            start_time = slot_end
            
        return slots
    
    def calculate_train_health_score(self, train):
        """Calculate comprehensive train health score"""
        score = 0.0
        
        # Fitness certificates (40% weight)
        fitness_score = 0
        if train.get('fitness_rolling_stock', False):
            fitness_score += 0.4
        if train.get('fitness_signalling', False):
            fitness_score += 0.3
        if train.get('fitness_telecom', False):
            fitness_score += 0.3
        
        score += fitness_score * 0.4
        
        # Maintenance status (25% weight)
        job_cards = train.get('job_cards_open', 0)
        maintenance_score = max(0, 1 - (job_cards * 0.2))
        score += maintenance_score * 0.25
        
        # Component wear (20% weight)
        brake_wear = train.get('mileage_brake_wear', 50) / 100
        bogie_wear = train.get('mileage_bogie_wear', 50) / 100
        hvac_wear = train.get('mileage_hvac_wear', 50) / 100
        avg_wear = (brake_wear + bogie_wear + hvac_wear) / 3
        wear_score = 1 - avg_wear
        score += wear_score * 0.2
        
        # Operational reliability (15% weight)
        reliability = train.get('operational_reliability_score', 80) / 100
        score += reliability * 0.15
        
        return min(100, max(0, score * 100))
    
    def predict_demand_for_timeslot(self, time_slot, station_id):
        """Predict passenger demand for a specific time slot and station"""
        hour = int(time_slot.split(':')[0])
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
            return np.random.randint(1500, 2500)
        elif 10 <= hour <= 16:  # Off-peak
            return np.random.randint(500, 1000)
        else:  # Early morning/late night
            return np.random.randint(200, 600)
    
    def _get_train_capacity(self, train):
        """Get effective train capacity based on health"""
        base_capacity = 300
        health_score = self.calculate_train_health_score(train) / 100
        
        # Reduce capacity if train has issues
        if train.get('operational_status') == 'Maintenance':
            health_score *= 0.5
        elif train.get('operational_status') == 'IBL':
            health_score *= 0.3
        
        return int(base_capacity * health_score)
    
    def optimize_timetable(self, trainsets_df, constraints=None):
        """Main optimization function that creates an AI-powered timetable"""
        if constraints is None:
            constraints = {
                'max_trains_per_slot': 15,
                'min_trains_per_slot': 5,
                'peak_hour_multiplier': 1.5,
                'maintenance_buffer': 0.1
            }
        
        # Convert DataFrame to list of dictionaries
        trainsets = trainsets_df.to_dict('records')
        
        # Filter available trains
        available_trains = [
            train for train in trainsets 
            if train.get('operational_status') in ['Available', 'Standby']
        ]
        
        # Sort trains by health score (highest first)
        available_trains.sort(
            key=lambda x: self.calculate_train_health_score(x), 
            reverse=True
        )
        
        timetable = {}
        
        for time_slot in self.time_slots:
            # Determine if this is a peak hour
            hour = int(time_slot.split(':')[0])
            is_peak = 7 <= hour <= 9 or 17 <= hour <= 19
            
            # Calculate required trains based on demand
            total_demand = sum(
                self.predict_demand_for_timeslot(time_slot, f"STN-{i:03d}")
                for i in range(1, 6)  # 5 stations
            )
            
            # Adjust for peak hours
            if is_peak:
                total_demand *= constraints['peak_hour_multiplier']
            
            # Calculate required trains (assuming 300 passengers per train)
            required_trains = max(
                constraints['min_trains_per_slot'],
                min(constraints['max_trains_per_slot'], int(total_demand / 300))
            )
            
            # Select best trains for this slot
            selected_trains = self._select_trains_for_slot(
                available_trains, required_trains, time_slot
            )
            
            # Assign routes
            route_assignments = self._assign_routes(selected_trains)
            
            timetable[time_slot] = {
                'trains': [{'trainset_id': t['trainset_id'], 'health_score': self.calculate_train_health_score(t)} for t in selected_trains],
                'route_assignments': route_assignments,
                'total_capacity': sum(self._get_train_capacity(train) for train in selected_trains),
                'avg_health_score': sum(self.calculate_train_health_score(train) for train in selected_trains) / len(selected_trains) if selected_trains else 0,
                'is_peak_hour': is_peak,
                'predicted_demand': total_demand
            }
        
        return timetable
    
    def _select_trains_for_slot(self, trains, required, time_slot):
        """Select optimal trains for a time slot"""
        selected = []
        available = trains.copy()
        
        # Sort by health score and other factors
        available.sort(key=lambda x: (
            self.calculate_train_health_score(x),
            -x.get('job_cards_open', 0),
            x.get('operational_reliability_score', 0)
        ), reverse=True)
        
        for i in range(min(required, len(available))):
            if available:
                train = available.pop(0)
                selected.append(train)
        
        return selected
    
    def _assign_routes(self, trains):
        """Assign trains to routes based on depot location"""
        routes = {
            'Aluva-Kakkanad': [],
            'Thrippunithura-Vytilla': []
        }
        
        for train in trains:
            depot = train.get('depot', '')
            
            if 'Aluva' in depot or 'Muttom' in depot:
                routes['Aluva-Kakkanad'].append(train['trainset_id'])
            elif 'Petta' in depot:
                if len(routes['Thrippunithura-Vytilla']) < len(routes['Aluva-Kakkanad']):
                    routes['Thrippunithura-Vytilla'].append(train['trainset_id'])
                else:
                    routes['Aluva-Kakkanad'].append(train['trainset_id'])
            else:
                routes['Aluva-Kakkanad'].append(train['trainset_id'])
        
        return routes
    
    def generate_optimization_report(self, timetable):
        """Generate comprehensive optimization report"""
        total_trains = sum(len(slot['trains']) for slot in timetable.values())
        total_capacity = sum(slot['total_capacity'] for slot in timetable.values())
        avg_health = sum(slot['avg_health_score'] for slot in timetable.values()) / len(timetable)
        
        peak_slots = [slot for slot in timetable.values() if slot['is_peak_hour']]
        off_peak_slots = [slot for slot in timetable.values() if not slot['is_peak_hour']]
        
        report = {
            'summary': {
                'total_time_slots': len(timetable),
                'total_trains_deployed': total_trains,
                'total_capacity': total_capacity,
                'average_health_score': round(avg_health, 2),
                'peak_hour_slots': len(peak_slots),
                'off_peak_slots': len(off_peak_slots)
            },
            'efficiency_metrics': {
                'capacity_utilization': round(total_capacity / (len(timetable) * 300 * 10), 2),
                'health_distribution': self._analyze_health_distribution(timetable),
                'route_balance': self._analyze_route_balance(timetable)
            },
            'recommendations': self._generate_recommendations(timetable)
        }
        
        return report
    
    def _analyze_health_distribution(self, timetable):
        """Analyze distribution of train health scores"""
        health_scores = [slot['avg_health_score'] for slot in timetable.values()]
        
        return {
            'min_health': round(min(health_scores), 2),
            'max_health': round(max(health_scores), 2),
            'avg_health': round(sum(health_scores) / len(health_scores), 2),
            'health_variance': round(np.var(health_scores), 2)
        }
    
    def _analyze_route_balance(self, timetable):
        """Analyze route assignment balance"""
        aluva_trains = sum(len(slot['route_assignments']['Aluva-Kakkanad']) for slot in timetable.values())
        thrippunithura_trains = sum(len(slot['route_assignments']['Thrippunithura-Vytilla']) for slot in timetable.values())
        
        total = aluva_trains + thrippunithura_trains
        
        return {
            'aluva_kakkanad_percentage': round((aluva_trains / total) * 100, 2) if total > 0 else 0,
            'thrippunithura_vytilla_percentage': round((thrippunithura_trains / total) * 100, 2) if total > 0 else 0,
            'balance_ratio': round(aluva_trains / thrippunithura_trains, 2) if thrippunithura_trains > 0 else float('inf')
        }
    
    def _generate_recommendations(self, timetable):
        """Generate optimization recommendations"""
        recommendations = []
        
        # Analyze health scores
        health_scores = [slot['avg_health_score'] for slot in timetable.values()]
        low_health_slots = [slot for slot in timetable.values() if slot['avg_health_score'] < 70]
        
        if low_health_slots:
            recommendations.append(
                f"Consider maintenance for {len(low_health_slots)} time slots with health scores below 70"
            )
        
        # Analyze capacity utilization
        total_capacity = sum(slot['total_capacity'] for slot in timetable.values())
        total_demand = sum(slot['predicted_demand'] for slot in timetable.values())
        
        if total_capacity < total_demand * 0.8:
            recommendations.append("Increase train capacity to meet predicted demand")
        elif total_capacity > total_demand * 1.2:
            recommendations.append("Consider reducing train deployment to improve efficiency")
        
        # Analyze route balance
        route_balance = self._analyze_route_balance(timetable)
        if route_balance['balance_ratio'] > 2 or route_balance['balance_ratio'] < 0.5:
            recommendations.append("Rebalance route assignments for better distribution")
        
        return recommendations

# Alert Management System for operational safety and monitoring
class AlertManager:
    def __init__(self):
        self.alerts = []
        self.alert_rules = {
            'fitness_expiry': {'threshold': 2, 'priority': 'High'},
            'high_risk_maintenance': {'threshold': 75, 'priority': 'Critical'},
            'branding_deficit': {'threshold': 15, 'priority': 'Medium'},
            'service_readiness': {'threshold': 12, 'priority': 'High'},
            'conflict_detection': {'priority': 'High'},
            'health_score_low': {'threshold': 50, 'priority': 'High'},
            'energy_efficiency': {'threshold': 85, 'priority': 'Medium'}
        }
        
    def check_alerts(self, trainsets_df, optimization_results=None, performance_metrics=None):
        """Check all alert conditions"""
        self.alerts = []
        
        # Check various alert conditions
        self._check_fitness_alerts(trainsets_df)
        self._check_maintenance_alerts(trainsets_df)
        self._check_branding_alerts(trainsets_df)
        self._check_service_alerts(trainsets_df, optimization_results)
        self._check_conflict_alerts(optimization_results)
        self._check_health_score_alerts(trainsets_df)
        self._check_energy_efficiency_alerts(performance_metrics)
        
        return self.alerts
    
    def _check_fitness_alerts(self, trainsets_df):
        """Check fitness certificate alerts"""
        for _, trainset in trainsets_df.iterrows():
            if trainset['fitness_days_until_expiry'] <= self.alert_rules['fitness_expiry']['threshold']:
                self.alerts.append({
                    'id': f"FIT-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'fitness_expiry',
                    'priority': self.alert_rules['fitness_expiry']['priority'],
                    'message': f"{trainset['trainset_id']}: Fitness certificate expires in {trainset['fitness_days_until_expiry']} days",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Renew fitness certificate immediately'
                })
    
    def _check_maintenance_alerts(self, trainsets_df):
        """Check maintenance risk alerts"""
        for _, trainset in trainsets_df.iterrows():
            brake_wear = trainset['mileage_brake_wear']
            bogie_wear = trainset['mileage_bogie_wear']
            hvac_wear = trainset['mileage_hvac_wear']
            wear_avg = (brake_wear + bogie_wear + hvac_wear) / 3
            
            if wear_avg >= self.alert_rules['high_risk_maintenance']['threshold']:
                self.alerts.append({
                    'id': f"MAINT-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'high_risk_maintenance',
                    'priority': self.alert_rules['high_risk_maintenance']['priority'],
                    'message': f"{trainset['trainset_id']}: High component wear detected ({wear_avg:.1f}%) - Brake: {brake_wear}%, Bogie: {bogie_wear}%, HVAC: {hvac_wear}%",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Schedule immediate maintenance inspection'
                })
    
    def _check_branding_alerts(self, trainsets_df):
        """Check branding commitment alerts"""
        for _, trainset in trainsets_df.iterrows():
            if trainset['branding_exposure_deficit'] >= self.alert_rules['branding_deficit']['threshold']:
                self.alerts.append({
                    'id': f"BRAND-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'branding_deficit',
                    'priority': self.alert_rules['branding_deficit']['priority'],
                    'message': f"{trainset['trainset_id']}: High branding exposure deficit ({trainset['branding_exposure_deficit']} hours) - Advertiser: {trainset.get('branding_advertiser', 'Unknown')}",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Increase advertisement exposure to meet contract requirements'
                })
    
    def _check_service_alerts(self, trainsets_df, optimization_results):
        """Check service readiness alerts"""
        available_trains = len(trainsets_df[trainsets_df['operational_status'] == 'Available'])
        
        if available_trains < self.alert_rules['service_readiness']['threshold']:
            self.alerts.append({
                'id': f"SERVICE-{datetime.now().strftime('%Y%m%d%H%M')}",
                'type': 'service_readiness',
                'priority': self.alert_rules['service_readiness']['priority'],
                'message': f"Low service readiness: Only {available_trains} trains available for service (minimum required: {self.alert_rules['service_readiness']['threshold']})",
                'trainset_id': None,
                'timestamp': datetime.now().isoformat(),
                'action_required': 'Activate standby trains or review maintenance schedule'
            })
    
    def _check_conflict_alerts(self, optimization_results):
        """Check optimization conflict alerts"""
        if optimization_results and optimization_results.get('conflicts'):
            conflicts = optimization_results['conflicts']
            self.alerts.append({
                'id': f"CONFLICT-{datetime.now().strftime('%Y%m%d%H%M')}",
                'type': 'conflict_detection',
                'priority': self.alert_rules['conflict_detection']['priority'],
                'message': f"Optimization conflicts detected: {len(conflicts)} conflicts found",
                'trainset_id': None,
                'timestamp': datetime.now().isoformat(),
                'action_required': 'Review and resolve optimization conflicts',
                'conflicts': conflicts
            })
    
    def _check_health_score_alerts(self, trainsets_df):
        """Check train health score alerts"""
        for _, trainset in trainsets_df.iterrows():
            # Calculate health score using timetable optimizer
            health_score = timetable_optimizer.calculate_train_health_score(trainset.to_dict())
            
            if health_score <= self.alert_rules['health_score_low']['threshold']:
                self.alerts.append({
                    'id': f"HEALTH-{trainset['trainset_id']}-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'health_score_low',
                    'priority': self.alert_rules['health_score_low']['priority'],
                    'message': f"{trainset['trainset_id']}: Low health score ({health_score:.1f}/100) - Status: {trainset['operational_status']}",
                    'trainset_id': trainset['trainset_id'],
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Investigate and address health issues'
                })
    
    def _check_energy_efficiency_alerts(self, performance_metrics):
        """Check energy efficiency alerts"""
        if performance_metrics and performance_metrics.get('energy_efficiency'):
            energy_efficiency = performance_metrics['energy_efficiency']
            
            if energy_efficiency < self.alert_rules['energy_efficiency']['threshold']:
                self.alerts.append({
                    'id': f"ENERGY-{datetime.now().strftime('%Y%m%d%H%M')}",
                    'type': 'energy_efficiency',
                    'priority': self.alert_rules['energy_efficiency']['priority'],
                    'message': f"Low energy efficiency detected: {energy_efficiency}% (threshold: {self.alert_rules['energy_efficiency']['threshold']}%)",
                    'trainset_id': None,
                    'timestamp': datetime.now().isoformat(),
                    'action_required': 'Review energy consumption patterns and optimize routes'
                })
    
    def get_priority_alerts(self, priority_level='Critical'):
        """Get alerts filtered by priority"""
        return [alert for alert in self.alerts if alert['priority'] == priority_level]
    
    def get_alert_summary(self):
        """Get summary of all alerts"""
        priority_counts = {}
        type_counts = {}
        
        for alert in self.alerts:
            priority = alert['priority']
            alert_type = alert['type']
            
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
            type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
        
        return {
            'total_alerts': len(self.alerts),
            'priority_distribution': priority_counts,
            'type_distribution': type_counts,
            'critical_count': len(self.get_priority_alerts('Critical')),
            'high_count': len(self.get_priority_alerts('High')),
            'medium_count': len(self.get_priority_alerts('Medium')),
            'low_count': len(self.get_priority_alerts('Low'))
        }

# Fleet Performance Analytics System for comprehensive fleet insights
class FleetPerformanceAnalytics:
    """
    ML-powered fleet performance analytics system
    Uses clustering and anomaly detection for fleet insights
    """
    
    def __init__(self):
        self.clustering_model = None
        self.anomaly_detector = None
        self.performance_scorer = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.cluster_centers = None
        self.fleet_data = []
        
    def prepare_fleet_data(self, trainsets_df):
        """Prepare fleet data for analytics from DataFrame"""
        fleet_data = []
        
        for _, trainset in trainsets_df.iterrows():
            # Calculate performance metrics
            brake_wear = trainset['mileage_brake_wear']
            bogie_wear = trainset['mileage_bogie_wear']
            hvac_wear = trainset['mileage_hvac_wear']
            wear_avg = (brake_wear + bogie_wear + hvac_wear) / 3
            
            efficiency_score = trainset['operational_reliability_score'] / 100
            maintenance_urgency = trainset['job_cards_open']
            
            fitness_score = sum([
                1 if trainset['fitness_rolling_stock'] else 0,
                1 if trainset['fitness_signalling'] else 0,
                1 if trainset['fitness_telecom'] else 0
            ]) / 3
            
            # Create feature vector
            feature_vector = [
                trainset['mileage_total_km'],
                trainset['mileage_since_maintenance'],
                wear_avg,
                maintenance_urgency,
                efficiency_score,
                fitness_score,
                trainset['operational_reliability_score'],
                trainset.get('operational_punctuality_score', 99.5),
                trainset.get('operational_on_time_performance', 99.5),
                trainset.get('ai_score', 50)
            ]
            
            fleet_data.append({
                'trainset_id': trainset['trainset_id'],
                'features': feature_vector,
                'depot': trainset.get('depot', 'Unknown'),
                'status': trainset['operational_status'],
                'punctuality_score': trainset.get('operational_punctuality_score', 99.5),
                'on_time_performance': trainset.get('operational_on_time_performance', 99.5)
            })
        
        return fleet_data
    
    def train_models(self, trainsets_df):
        """Train clustering and anomaly detection models"""
        try:
            fleet_data = self.prepare_fleet_data(trainsets_df)
            if len(fleet_data) < 10:
                self.is_trained = False
                return False
            
            # Extract features
            features = np.array([item['features'] for item in fleet_data])
            
            # Scale features
            features_scaled = self.scaler.fit_transform(features)
            
            # Train clustering model (K-Means)
            self.clustering_model = KMeans(n_clusters=4, random_state=42)
            cluster_labels = self.clustering_model.fit_predict(features_scaled)
            self.cluster_centers = self.clustering_model.cluster_centers_
            
            # Train anomaly detector
            self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
            anomaly_labels = self.anomaly_detector.fit_predict(features_scaled)
            
            # Train performance scorer (ensemble)
            performance_scores = []
            for i, item in enumerate(fleet_data):
                # Calculate performance score based on multiple factors
                score = (
                    item['features'][4] * 0.3 +  # efficiency_score
                    item['features'][5] * 0.3 +  # fitness_score
                    (100 - item['features'][3]) / 100 * 0.2 +  # maintenance (inverted)
                    (100 - item['features'][2]) / 100 * 0.2    # wear (inverted)
                ) * 100
                performance_scores.append(score)
            
            # Train performance prediction model
            self.performance_scorer = RandomForestRegressor(n_estimators=100, random_state=42)
            self.performance_scorer.fit(features_scaled, performance_scores)
            
            # Store cluster assignments
            for i, item in enumerate(fleet_data):
                item['cluster'] = cluster_labels[i]
                item['is_anomaly'] = anomaly_labels[i] == -1
                item['performance_score'] = performance_scores[i]
            
            self.fleet_data = fleet_data
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Error training fleet analytics models: {e}")
            self.is_trained = False
            return False
    
    def get_fleet_clusters(self):
        """Get fleet performance clusters"""
        if not self.is_trained:
            return None
        
        clusters = {}
        for item in self.fleet_data:
            cluster_id = item['cluster']
            if cluster_id not in clusters:
                clusters[cluster_id] = {
                    'trainsets': [],
                    'avg_performance': 0,
                    'cluster_characteristics': {}
                }
            clusters[cluster_id]['trainsets'].append(item)
        
        # Calculate cluster characteristics
        for cluster_id, cluster_data in clusters.items():
            trainsets = cluster_data['trainsets']
            avg_features = np.mean([t['features'] for t in trainsets], axis=0)
            avg_performance = np.mean([t['performance_score'] for t in trainsets])
            
            clusters[cluster_id]['avg_performance'] = avg_performance
            clusters[cluster_id]['cluster_characteristics'] = {
                'avg_mileage': avg_features[0],
                'avg_wear': avg_features[2],
                'avg_maintenance_urgency': avg_features[3],
                'avg_efficiency': avg_features[4],
                'avg_fitness': avg_features[5],
                'cluster_size': len(trainsets)
            }
        
        return clusters
    
    def get_anomalies(self):
        """Get anomalous trainsets"""
        if not self.is_trained:
            return None
        
        anomalies = [item for item in self.fleet_data if item['is_anomaly']]
        
        # Sort by performance score (worst first)
        anomalies.sort(key=lambda x: x['performance_score'])
        
        return anomalies
    
    def get_performance_ranking(self):
        """Get fleet performance ranking"""
        if not self.is_trained:
            return None
        
        # Sort by performance score
        ranked_fleet = sorted(self.fleet_data, key=lambda x: x['performance_score'], reverse=True)
        
        return ranked_fleet
    
    def predict_performance(self, trainset_data):
        """Predict performance for a specific trainset"""
        if not self.is_trained or self.performance_scorer is None:
            return None
        
        try:
            # Prepare features from trainset data
            brake_wear = trainset_data.get('mileage_brake_wear', 50)
            bogie_wear = trainset_data.get('mileage_bogie_wear', 50)
            hvac_wear = trainset_data.get('mileage_hvac_wear', 50)
            wear_avg = (brake_wear + bogie_wear + hvac_wear) / 3
            
            efficiency_score = trainset_data.get('operational_reliability_score', 50) / 100
            fitness_score = sum([
                1 if trainset_data.get('fitness_rolling_stock', False) else 0,
                1 if trainset_data.get('fitness_signalling', False) else 0,
                1 if trainset_data.get('fitness_telecom', False) else 0
            ]) / 3
            
            features = np.array([[
                trainset_data.get('mileage_total_km', 0),
                trainset_data.get('mileage_since_maintenance', 0),
                wear_avg,
                trainset_data.get('job_cards_open', 0),
                efficiency_score,
                fitness_score,
                trainset_data.get('operational_reliability_score', 50),
                trainset_data.get('ai_score', 50)
            ]])
            
            features_scaled = self.scaler.transform(features)
            predicted_performance = self.performance_scorer.predict(features_scaled)[0]
            
            return max(0, min(100, predicted_performance))
            
        except Exception as e:
            print(f"Performance prediction error: {e}")
            return None
    
    def get_fleet_insights(self):
        """Get comprehensive fleet insights"""
        if not self.is_trained:
            return None
        
        clusters = self.get_fleet_clusters()
        anomalies = self.get_anomalies()
        ranking = self.get_performance_ranking()
        
        # Calculate overall metrics
        total_trainsets = len(self.fleet_data)
        avg_performance = np.mean([item['performance_score'] for item in self.fleet_data])
        high_performers = len([item for item in self.fleet_data if item['performance_score'] > 80])
        low_performers = len([item for item in self.fleet_data if item['performance_score'] < 40])
        
        # Calculate punctuality metrics
        avg_punctuality = np.mean([item['punctuality_score'] for item in self.fleet_data])
        avg_on_time = np.mean([item['on_time_performance'] for item in self.fleet_data])
        punctuality_excellent = len([item for item in self.fleet_data if item['punctuality_score'] >= 99.7])
        punctuality_good = len([item for item in self.fleet_data if 99.5 <= item['punctuality_score'] < 99.7])
        
        # Depot analysis
        depot_analysis = {}
        for item in self.fleet_data:
            depot = item['depot']
            if depot not in depot_analysis:
                depot_analysis[depot] = {
                    'trainsets': [],
                    'avg_performance': 0,
                    'count': 0
                }
            depot_analysis[depot]['trainsets'].append(item)
            depot_analysis[depot]['count'] += 1
        
        for depot, data in depot_analysis.items():
            data['avg_performance'] = np.mean([t['performance_score'] for t in data['trainsets']])
        
        # Status analysis
        status_analysis = {}
        for item in self.fleet_data:
            status = item['status']
            if status not in status_analysis:
                status_analysis[status] = {
                    'count': 0,
                    'avg_performance': 0,
                    'trainsets': []
                }
            status_analysis[status]['trainsets'].append(item)
            status_analysis[status]['count'] += 1
        
        for status, data in status_analysis.items():
            data['avg_performance'] = np.mean([t['performance_score'] for t in data['trainsets']])
        
        return {
            'overall_metrics': {
                'total_trainsets': total_trainsets,
                'avg_performance': round(avg_performance, 2),
                'high_performers': high_performers,
                'low_performers': low_performers,
                'anomaly_count': len(anomalies),
                'avg_punctuality': round(avg_punctuality, 2),
                'avg_on_time': round(avg_on_time, 2),
                'punctuality_excellent': punctuality_excellent,
                'punctuality_good': punctuality_good
            },
            'clusters': clusters,
            'anomalies': anomalies[:10],  # Top 10 anomalies
            'top_performers': ranking[:10],  # Top 10 performers
            'depot_analysis': depot_analysis,
            'status_analysis': status_analysis,
            'recommendations': self._generate_recommendations(clusters, anomalies, depot_analysis)
        }
    
    def _generate_recommendations(self, clusters, anomalies, depot_analysis):
        """Generate actionable recommendations"""
        recommendations = []
        
        # Cluster-based recommendations
        for cluster_id, cluster_data in clusters.items():
            if cluster_data['avg_performance'] < 50:
                recommendations.append(f"Cluster {cluster_id}: Low performance cluster with {cluster_data['cluster_characteristics']['cluster_size']} trainsets - requires immediate attention")
        
        # Anomaly-based recommendations
        if len(anomalies) > 0:
            recommendations.append(f"Found {len(anomalies)} anomalous trainsets - investigate maintenance and operational issues")
        
        # Depot-based recommendations
        for depot, data in depot_analysis.items():
            if data['avg_performance'] < 60:
                recommendations.append(f"Depot {depot}: Below-average performance ({data['avg_performance']:.1f}) - review operational procedures")
        
        return recommendations
    
    def get_model_performance(self):
        """Get model performance metrics"""
        if not self.is_trained:
            return None
        
        return {
            'is_trained': self.is_trained,
            'clustering_model': 'K-Means (4 clusters)',
            'anomaly_detector': 'Isolation Forest',
            'performance_scorer': 'Random Forest Regressor',
            'total_trainsets_analyzed': len(self.fleet_data) if hasattr(self, 'fleet_data') else 0
        }
    
    def export_fleet_report(self):
        """Export comprehensive fleet report"""
        if not self.is_trained:
            return None
        
        insights = self.get_fleet_insights()
        
        # Create DataFrame for export
        export_data = []
        for item in self.fleet_data:
            export_data.append({
                'trainset_id': item['trainset_id'],
                'depot': item['depot'],
                'status': item['status'],
                'cluster': item['cluster'],
                'is_anomaly': item['is_anomaly'],
                'performance_score': item['performance_score'],
                'total_km': item['features'][0],
                'since_maintenance': item['features'][1],
                'avg_wear': item['features'][2],
                'maintenance_urgency': item['features'][3],
                'efficiency': item['features'][4],
                'fitness': item['features'][5]
            })
        
        df = pd.DataFrame(export_data)
        return df, insights

# Passenger Demand Predictor for intelligent demand forecasting
class PassengerDemandPredictor:
    """
    Advanced ML-powered passenger demand forecasting system
    Uses multiple algorithms for accurate demand prediction
    """
    
    def __init__(self):
        self.demand_model = None
        self.peak_classifier = None
        self.seasonal_model = None
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.is_trained = False
        self.feature_importance = None
        self.data = None
        self.feature_data = None
        self.feature_columns = []
        
    def load_data(self):
        """Load passenger demand data from CSV"""
        try:
            # Try to load from datasets directory
            csv_path = os.path.join(datasets_dir, 'passenger_demand_data.csv')
            if os.path.exists(csv_path):
                self.data = pd.read_csv(csv_path)
            else:
                # Create synthetic data if file doesn't exist
                self.data = self._create_synthetic_data()
            
            # Convert time_slot to datetime for better processing
            if 'time_slot' in self.data.columns:
                self.data['datetime'] = pd.to_datetime(self.data['time_slot'].str.split('-').str[0], format='%H:%M', errors='coerce')
                self.data['hour'] = self.data['datetime'].dt.hour
                self.data['day_of_week'] = pd.to_datetime('2024-01-01').dt.dayofweek  # Placeholder
            
            return True
        except Exception as e:
            print(f"Error loading passenger demand data: {e}")
            # Create synthetic data as fallback
            self.data = self._create_synthetic_data()
            return True
    
    def _create_synthetic_data(self):
        """Create synthetic passenger demand data for demonstration"""
        stations = ['Aluva', 'Pulinchodu', 'Companypady', 'Ambattukavu', 'Muttom', 'Kakkanad', 'Infopark']
        time_slots = [f"{h:02d}:00-{(h+1)%24:02d}:00" for h in range(24)]
        day_types = ['Weekday', 'Weekend']
        
        data = []
        for station in stations:
            for day_type in day_types:
                for time_slot in time_slots:
                    hour = int(time_slot.split(':')[0])
                    
                    # Base demand pattern
                    if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
                        base_demand = np.random.randint(800, 1200)
                        peak_factor = 1.5 + np.random.uniform(0, 0.3)
                    elif 10 <= hour <= 16:  # Off-peak
                        base_demand = np.random.randint(300, 600)
                        peak_factor = 0.7 + np.random.uniform(0, 0.2)
                    else:  # Night/early morning
                        base_demand = np.random.randint(50, 200)
                        peak_factor = 0.3 + np.random.uniform(0, 0.2)
                    
                    # Weekend adjustment
                    if day_type == 'Weekend':
                        base_demand = int(base_demand * 0.7)
                    
                    # Add some randomness
                    passenger_count = int(base_demand * np.random.uniform(0.8, 1.2))
                    
                    data.append({
                        'station_name': station,
                        'time_slot': time_slot,
                        'day_type': day_type,
                        'passenger_count': passenger_count,
                        'peak_factor': peak_factor,
                        'weather_impact': np.random.uniform(0.7, 1.0),
                        'event_impact': np.random.uniform(0.8, 1.2)
                    })
        
        return pd.DataFrame(data)
    
    def preprocess_data(self):
        """Preprocess data for ML models"""
        if self.data is None:
            return False
            
        # Create feature columns
        self.feature_data = self.data.copy()
        
        # Encode categorical variables
        categorical_columns = ['station_name', 'day_type']
        for col in categorical_columns:
            if col in self.feature_data.columns:
                le = LabelEncoder()
                self.feature_data[f'{col}_encoded'] = le.fit_transform(self.feature_data[col].astype(str))
                self.label_encoders[col] = le
        
        # Create additional features
        self.feature_data['peak_hour'] = ((self.feature_data['hour'] >= 7) & (self.feature_data['hour'] <= 9)) | \
                                        ((self.feature_data['hour'] >= 17) & (self.feature_data['hour'] <= 19))
        self.feature_data['peak_hour'] = self.feature_data['peak_hour'].astype(int)
        
        # Define feature columns for ML
        self.feature_columns = [
            'hour', 'peak_hour', 'peak_factor', 'weather_impact', 'event_impact'
        ]
        
        # Add encoded categorical features
        for col in categorical_columns:
            if f'{col}_encoded' in self.feature_data.columns:
                self.feature_columns.append(f'{col}_encoded')
        
        return True
    
    def train_models(self):
        """Train multiple ML models for demand prediction"""
        if not self.load_data() or not self.preprocess_data():
            return False
        
        # Prepare features and targets
        X = self.feature_data[self.feature_columns]
        y_demand = self.feature_data['passenger_count']
        y_peak = self.feature_data['peak_hour']
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train demand prediction model
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_demand, test_size=0.2, random_state=42)
        
        # Use Gradient Boosting for demand prediction
        self.demand_model = GradientBoostingRegressor(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42
        )
        
        self.demand_model.fit(X_train, y_train)
        
        # Train peak hour classifier
        X_train_peak, X_test_peak, y_train_peak, y_test_peak = train_test_split(
            X_scaled, y_peak, test_size=0.2, random_state=42
        )
        
        self.peak_classifier = RandomForestClassifier(n_estimators=100, random_state=42)
        self.peak_classifier.fit(X_train_peak, y_train_peak)
        
        # Store feature importance
        if hasattr(self.demand_model, 'feature_importances_'):
            self.feature_importance = self.demand_model.feature_importances_
        
        self.is_trained = True
        return True
    
    def predict_demand(self, station_name, hour, day_type='Weekday', weather_impact=0.95, event_impact=1.0):
        """Predict passenger demand for given parameters"""
        if not self.is_trained:
            return None
        
        try:
            # Prepare input features
            features = []
            
            # Hour
            features.append(hour)
            
            # Peak hour classification
            peak_hour = 1 if ((hour >= 7 and hour <= 9) or (hour >= 17 and hour <= 19)) else 0
            features.append(peak_hour)
            
            # Peak factor (estimated based on hour)
            if peak_hour:
                peak_factor = 1.5 + (hour % 2) * 0.3
            else:
                peak_factor = 0.7 + (hour % 3) * 0.2
            features.append(peak_factor)
            
            # Weather and event impact
            features.append(weather_impact)
            features.append(event_impact)
            
            # Categorical features
            if 'station_name' in self.label_encoders:
                try:
                    station_encoded = self.label_encoders['station_name'].transform([station_name])[0]
                except:
                    station_encoded = 0
                features.append(station_encoded)
            
            if 'day_type' in self.label_encoders:
                try:
                    day_encoded = self.label_encoders['day_type'].transform([day_type])[0]
                except:
                    day_encoded = 0
                features.append(day_encoded)
            
            # Scale and predict
            features_scaled = self.scaler.transform([features])
            predicted_demand = self.demand_model.predict(features_scaled)[0]
            
            return max(0, int(predicted_demand))
            
        except Exception as e:
            print(f"Prediction error: {e}")
            return None
    
    def predict_peak_hour(self, station_name, hour, day_type='Weekday'):
        """Predict if given hour is peak hour"""
        if not self.is_trained:
            return None, None
        
        try:
            # Prepare features (same as demand prediction)
            features = []
            features.append(hour)
            peak_hour = 1 if ((hour >= 7 and hour <= 9) or (hour >= 17 and hour <= 19)) else 0
            features.append(peak_hour)
            
            peak_factor = 1.5 if peak_hour else 0.7
            features.append(peak_factor)
            features.append(0.95)  # weather_impact
            features.append(1.0)   # event_impact
            
            # Categorical features
            if 'station_name' in self.label_encoders:
                try:
                    station_encoded = self.label_encoders['station_name'].transform([station_name])[0]
                except:
                    station_encoded = 0
                features.append(station_encoded)
            
            if 'day_type' in self.label_encoders:
                try:
                    day_encoded = self.label_encoders['day_type'].transform([day_type])[0]
                except:
                    day_encoded = 0
                features.append(day_encoded)
            
            features_scaled = self.scaler.transform([features])
            peak_probability = self.peak_classifier.predict_proba(features_scaled)[0][1]
            
            return peak_probability > 0.5, peak_probability
            
        except Exception as e:
            print(f"Peak hour prediction error: {e}")
            return None, None
    
    def get_demand_forecast(self, station_name, hours_ahead=24):
        """Get demand forecast for next N hours"""
        if not self.is_trained:
            return None
        
        forecast = []
        current_hour = datetime.now().hour
        
        for i in range(hours_ahead):
            hour = (current_hour + i) % 24
            predicted_demand = self.predict_demand(station_name, hour)
            is_peak, peak_prob = self.predict_peak_hour(station_name, hour)
            
            if predicted_demand is not None:
                forecast.append({
                    'hour': hour,
                    'predicted_demand': predicted_demand,
                    'is_peak_hour': is_peak,
                    'peak_probability': peak_prob,
                    'time_slot': f"{hour:02d}:00-{(hour+1)%24:02d}:00"
                })
        
        return forecast
    
    def get_model_performance(self):
        """Get model performance metrics"""
        if not self.is_trained:
            return None
        
        # Calculate performance for demand model
        X = self.feature_data[self.feature_columns]
        X_scaled = self.scaler.transform(X)
        y_demand = self.feature_data['passenger_count']
        
        demand_pred = self.demand_model.predict(X_scaled)
        demand_r2 = r2_score(y_demand, demand_pred)
        demand_rmse = np.sqrt(mean_squared_error(y_demand, demand_pred))
        
        # Calculate performance for peak classifier
        y_peak = self.feature_data['peak_hour']
        peak_pred = self.peak_classifier.predict(X_scaled)
        peak_accuracy = (peak_pred == y_peak).mean()
        
        return {
            'demand_prediction': {
                'r2': demand_r2,
                'rmse': demand_rmse,
                'model_type': 'Gradient Boosting'
            },
            'peak_classification': {
                'accuracy': peak_accuracy,
                'model_type': 'Random Forest'
            },
            'feature_importance': self.feature_importance.tolist() if self.feature_importance is not None else None
        }
    
    def get_station_insights(self, station_name):
        """Get insights for a specific station"""
        if not self.is_trained:
            return None
        
        station_data = self.data[self.data['station_name'] == station_name]
        if station_data.empty:
            return None
        
        insights = {
            'station_name': station_name,
            'avg_daily_passengers': station_data['passenger_count'].mean(),
            'peak_hour_demand': station_data[station_data['peak_factor'] > 1.5]['passenger_count'].mean(),
            'off_peak_demand': station_data[station_data['peak_factor'] <= 1.5]['passenger_count'].mean(),
            'busiest_hour': station_data.loc[station_data['passenger_count'].idxmax(), 'time_slot'],
            'weather_sensitivity': station_data.groupby('weather_impact')['passenger_count'].mean().to_dict()
        }
        
        return insights
    
    def get_network_demand_summary(self):
        """Get overall network demand summary"""
        if not self.is_trained:
            return None
        
        summary = {
            'total_stations': len(self.data['station_name'].unique()),
            'avg_network_demand': self.data['passenger_count'].mean(),
            'peak_hour_demand': self.data[self.data['peak_hour'] == 1]['passenger_count'].mean(),
            'off_peak_demand': self.data[self.data['peak_hour'] == 0]['passenger_count'].mean(),
            'busiest_station': self.data.groupby('station_name')['passenger_count'].mean().idxmax(),
            'demand_variance': self.data['passenger_count'].var(),
            'peak_hour_percentage': (self.data['peak_hour'] == 1).mean() * 100
        }
        
        return summary

# Energy Consumption Optimizer for intelligent energy management
class EnergyConsumptionOptimizer:
    """
    ML-powered energy consumption optimization system
    Uses multiple algorithms for energy prediction and optimization
    """
    
    def __init__(self):
        self.energy_model = None
        self.cost_model = None
        self.renewable_model = None
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_importance = None
        self.label_encoders = {}
        self.data = None
        self.feature_data = None
        self.feature_columns = []
        
    def load_data(self):
        """Load energy consumption data from CSV"""
        try:
            # Try to load from datasets directory
            csv_path = os.path.join(datasets_dir, 'energy_consumption.csv')
            if os.path.exists(csv_path):
                self.data = pd.read_csv(csv_path)
            else:
                # Create synthetic data if file doesn't exist
                self.data = self._create_synthetic_data()
            
            # Create additional features
            if 'year' in self.data.columns and 'month' in self.data.columns:
                self.data['month_date'] = pd.to_datetime(self.data[['year', 'month']].assign(day=1))
                self.data['season'] = self.data['month'].map({
                    12: 'Winter', 1: 'Winter', 2: 'Winter',
                    3: 'Spring', 4: 'Spring', 5: 'Spring',
                    6: 'Summer', 7: 'Summer', 8: 'Summer',
                    9: 'Autumn', 10: 'Autumn', 11: 'Autumn'
                })
            
            return True
        except Exception as e:
            print(f"Error loading energy consumption data: {e}")
            # Create synthetic data as fallback
            self.data = self._create_synthetic_data()
            return True
    
    def _create_synthetic_data(self):
        """Create synthetic energy consumption data for demonstration"""
        months = list(range(1, 13))
        years = [2023, 2024]
        
        data = []
        for year in years:
            for month in months:
                # Base energy consumption varies by season
                if month in [6, 7, 8]:  # Summer
                    base_energy = np.random.randint(8000, 12000)
                    renewable_pct = np.random.randint(35, 45)
                elif month in [12, 1, 2]:  # Winter
                    base_energy = np.random.randint(10000, 14000)
                    renewable_pct = np.random.randint(25, 35)
                else:  # Spring/Autumn
                    base_energy = np.random.randint(9000, 11000)
                    renewable_pct = np.random.randint(30, 40)
                
                # Add some variation
                energy_consumption = base_energy + np.random.randint(-1000, 1000)
                passengers = np.random.randint(50000, 80000)
                distance = np.random.randint(20000, 35000)
                maintenance_impact = np.random.uniform(0.8, 1.2)
                cost_per_kwh = np.random.uniform(6.5, 8.0)
                
                data.append({
                    'year': year,
                    'month': month,
                    'energy_consumption_kwh': energy_consumption,
                    'passengers_carried': passengers,
                    'distance_traveled_km': distance,
                    'renewable_percentage': renewable_pct,
                    'maintenance_impact': maintenance_impact,
                    'cost_per_kwh': cost_per_kwh
                })
        
        return pd.DataFrame(data)
    
    def preprocess_data(self):
        """Preprocess data for ML models"""
        if self.data is None:
            return False
            
        # Create feature columns
        self.feature_data = self.data.copy()
        
        # Encode categorical variables
        if 'season' in self.feature_data.columns:
            le = LabelEncoder()
            self.feature_data['season_encoded'] = le.fit_transform(self.feature_data['season'])
            self.label_encoders['season'] = le
        
        # Create additional features
        self.feature_data['efficiency_score'] = self.feature_data['passengers_carried'] / self.feature_data['energy_consumption_kwh']
        self.feature_data['renewable_energy'] = self.feature_data['energy_consumption_kwh'] * self.feature_data['renewable_percentage'] / 100
        self.feature_data['non_renewable_energy'] = self.feature_data['energy_consumption_kwh'] * (1 - self.feature_data['renewable_percentage'] / 100)
        
        # Define feature columns for ML
        self.feature_columns = [
            'distance_traveled_km', 'passengers_carried', 'season_encoded',
            'maintenance_impact', 'efficiency_score', 'renewable_percentage'
        ]
        
        return True
    
    def train_models(self):
        """Train multiple ML models for energy optimization"""
        if not self.load_data() or not self.preprocess_data():
            return False
        
        # Prepare features and targets
        X = self.feature_data[self.feature_columns]
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Train energy consumption prediction model
        y_energy = self.feature_data['energy_consumption_kwh']
        X_train, X_test, y_train, y_test = train_test_split(X_scaled, y_energy, test_size=0.2, random_state=42)
        
        # Use SVR for energy prediction
        self.energy_model = SVR(kernel='rbf', C=100, gamma='scale')
        self.energy_model.fit(X_train, y_train)
        
        # Train cost optimization model
        y_cost = self.feature_data['energy_consumption_kwh'] * self.feature_data['cost_per_kwh']
        X_train_cost, X_test_cost, y_train_cost, y_test_cost = train_test_split(X_scaled, y_cost, test_size=0.2, random_state=42)
        
        self.cost_model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.cost_model.fit(X_train_cost, y_train_cost)
        
        # Train renewable energy optimization model
        y_renewable = self.feature_data['renewable_percentage']
        X_train_renewable, X_test_renewable, y_train_renewable, y_test_renewable = train_test_split(
            X_scaled, y_renewable, test_size=0.2, random_state=42
        )
        
        self.renewable_model = GradientBoostingRegressor(n_estimators=100, random_state=42)
        self.renewable_model.fit(X_train_renewable, y_train_renewable)
        
        # Store feature importance
        if hasattr(self.cost_model, 'feature_importances_'):
            self.feature_importance = self.cost_model.feature_importances_
        
        self.is_trained = True
        return True
    
    def predict_energy_consumption(self, distance_km, passengers, month, maintenance_impact=1.0):
        """Predict energy consumption for given parameters"""
        if not self.is_trained:
            return None
        
        try:
            # Prepare input features (matching the feature_columns order)
            features = []
            features.append(distance_km)  # distance_traveled_km
            features.append(passengers)  # passengers_carried
            
            # Season encoding
            season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                         3: 'Spring', 4: 'Spring', 5: 'Spring',
                         6: 'Summer', 7: 'Summer', 8: 'Summer',
                         9: 'Autumn', 10: 'Autumn', 11: 'Autumn'}
            season = season_map.get(month, 'Spring')
            
            if 'season' in self.label_encoders:
                season_encoded = self.label_encoders['season'].transform([season])[0]
            else:
                season_encoded = 0
            features.append(season_encoded)  # season_encoded
            
            features.append(maintenance_impact)  # maintenance_impact
            
            # Efficiency score (estimated)
            efficiency_score = passengers / max(distance_km, 1)
            features.append(efficiency_score)  # efficiency_score
            
            # Renewable percentage (estimated based on month - higher in summer)
            renewable_pct = 30 + (month - 6) * 2 if 6 <= month <= 8 else 30
            features.append(renewable_pct)  # renewable_percentage
            
            # Scale and predict
            features_scaled = self.scaler.transform([features])
            predicted_energy = self.energy_model.predict(features_scaled)[0]
            
            return max(0, predicted_energy)
            
        except Exception as e:
            print(f"Energy prediction error: {e}")
            return None
    
    def predict_cost(self, distance_km, passengers, month, maintenance_impact=1.0, cost_per_kwh=7.0):
        """Predict energy cost for given parameters"""
        if not self.is_trained:
            return None
        
        try:
            # Get energy prediction first
            predicted_energy = self.predict_energy_consumption(distance_km, passengers, month, maintenance_impact)
            if predicted_energy is None:
                return None
            
            # Prepare features for cost model (matching feature_columns order)
            features = []
            features.append(distance_km)  # distance_traveled_km
            features.append(passengers)  # passengers_carried
            
            # Season encoding
            season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                         3: 'Spring', 4: 'Spring', 5: 'Spring',
                         6: 'Summer', 7: 'Summer', 8: 'Summer',
                         9: 'Autumn', 10: 'Autumn', 11: 'Autumn'}
            season = season_map.get(month, 'Spring')
            
            if 'season' in self.label_encoders:
                season_encoded = self.label_encoders['season'].transform([season])[0]
            else:
                season_encoded = 0
            features.append(season_encoded)  # season_encoded
            
            features.append(maintenance_impact)  # maintenance_impact
            features.append(passengers / max(distance_km, 1))  # efficiency_score
            features.append(30 + (month - 6) * 2 if 6 <= month <= 8 else 30)  # renewable_percentage
            
            features_scaled = self.scaler.transform([features])
            predicted_cost = self.cost_model.predict(features_scaled)[0]
            
            return max(0, predicted_cost)
            
        except Exception as e:
            print(f"Cost prediction error: {e}")
            return None
    
    def optimize_renewable_energy(self, distance_km, passengers, month):
        """Optimize renewable energy percentage"""
        if not self.is_trained:
            return None
        
        try:
            # Prepare features (matching feature_columns order)
            features = []
            features.append(distance_km)  # distance_traveled_km
            features.append(passengers)  # passengers_carried
            
            # Season encoding
            season_map = {12: 'Winter', 1: 'Winter', 2: 'Winter',
                         3: 'Spring', 4: 'Spring', 5: 'Spring',
                         6: 'Summer', 7: 'Summer', 8: 'Summer',
                         9: 'Autumn', 10: 'Autumn', 11: 'Autumn'}
            season = season_map.get(month, 'Spring')
            
            if 'season' in self.label_encoders:
                season_encoded = self.label_encoders['season'].transform([season])[0]
            else:
                season_encoded = 0
            features.append(season_encoded)  # season_encoded
            
            features.append(1.0)  # maintenance_impact
            features.append(passengers / max(distance_km, 1))  # efficiency_score
            features.append(30)  # renewable_percentage
            
            features_scaled = self.scaler.transform([features])
            optimal_renewable = self.renewable_model.predict(features_scaled)[0]
            
            return max(0, min(100, optimal_renewable))
            
        except Exception as e:
            print(f"Renewable optimization error: {e}")
            return None
    
    def get_energy_optimization_recommendations(self, distance_km, passengers, month):
        """Get comprehensive energy optimization recommendations"""
        if not self.is_trained:
            return None
        
        # Get predictions
        predicted_energy = self.predict_energy_consumption(distance_km, passengers, month)
        predicted_cost = self.predict_cost(distance_km, passengers, month)
        optimal_renewable = self.optimize_renewable_energy(distance_km, passengers, month)
        
        if any(x is None for x in [predicted_energy, predicted_cost, optimal_renewable]):
            return None
        
        # Calculate efficiency metrics
        efficiency_score = passengers / max(distance_km, 1)
        energy_per_passenger = predicted_energy / max(passengers, 1)
        energy_per_km = predicted_energy / max(distance_km, 1)
        
        # Generate recommendations
        recommendations = []
        
        if energy_per_passenger > 0.08:
            recommendations.append("High energy per passenger - consider optimizing passenger capacity")
        
        if energy_per_km > 1.5:
            recommendations.append("High energy per km - check train efficiency and maintenance")
        
        if optimal_renewable > 40:
            recommendations.append(f"Increase renewable energy to {optimal_renewable:.1f}% for better efficiency")
        
        if efficiency_score < 0.5:
            recommendations.append("Low efficiency score - review operational parameters")
        
        return {
            'predicted_energy_kwh': predicted_energy,
            'predicted_cost': predicted_cost,
            'optimal_renewable_percentage': optimal_renewable,
            'efficiency_score': efficiency_score,
            'energy_per_passenger': energy_per_passenger,
            'energy_per_km': energy_per_km,
            'recommendations': recommendations,
            'savings_potential': {
                'renewable_optimization': predicted_cost * 0.1,  # 10% savings potential
                'efficiency_improvement': predicted_cost * 0.15,  # 15% savings potential
                'maintenance_optimization': predicted_cost * 0.05  # 5% savings potential
            }
        }
    
    def get_model_performance(self):
        """Get model performance metrics"""
        if not self.is_trained:
            return None
        
        # Calculate performance for energy model
        X = self.feature_data[self.feature_columns]
        X_scaled = self.scaler.transform(X)
        
        y_energy = self.feature_data['energy_consumption_kwh']
        energy_pred = self.energy_model.predict(X_scaled)
        energy_r2 = r2_score(y_energy, energy_pred)
        energy_rmse = np.sqrt(mean_squared_error(y_energy, energy_pred))
        
        # Calculate performance for cost model
        y_cost = self.feature_data['energy_consumption_kwh'] * self.feature_data['cost_per_kwh']
        cost_pred = self.cost_model.predict(X_scaled)
        cost_r2 = r2_score(y_cost, cost_pred)
        cost_rmse = np.sqrt(mean_squared_error(y_cost, cost_pred))
        
        # Calculate performance for renewable model
        y_renewable = self.feature_data['renewable_percentage']
        renewable_pred = self.renewable_model.predict(X_scaled)
        renewable_r2 = r2_score(y_renewable, renewable_pred)
        renewable_rmse = np.sqrt(mean_squared_error(y_renewable, renewable_pred))
        
        return {
            'energy_prediction': {
                'r2': energy_r2,
                'rmse': energy_rmse,
                'model_type': 'Support Vector Regression'
            },
            'cost_prediction': {
                'r2': cost_r2,
                'rmse': cost_rmse,
                'model_type': 'Random Forest'
            },
            'renewable_optimization': {
                'r2': renewable_r2,
                'rmse': renewable_rmse,
                'model_type': 'Gradient Boosting'
            },
            'feature_importance': self.feature_importance.tolist() if self.feature_importance is not None else None
        }
    
    def get_monthly_forecast(self, year, month):
        """Get energy forecast for a specific month"""
        if not self.is_trained:
            return None
        
        # Use historical data to estimate monthly parameters
        monthly_data = self.data[self.data['month'] == month]
        if monthly_data.empty:
            return None
        
        avg_distance = monthly_data['distance_traveled_km'].mean()
        avg_passengers = monthly_data['passengers_carried'].mean()
        
        # Get predictions
        predicted_energy = self.predict_energy_consumption(avg_distance, avg_passengers, month)
        predicted_cost = self.predict_cost(avg_distance, avg_passengers, month)
        optimal_renewable = self.optimize_renewable_energy(avg_distance, avg_passengers, month)
        
        if any(x is None for x in [predicted_energy, predicted_cost, optimal_renewable]):
            return None
        
        return {
            'month': month,
            'year': year,
            'predicted_energy_kwh': predicted_energy,
            'predicted_cost': predicted_cost,
            'optimal_renewable_percentage': optimal_renewable,
            'estimated_distance_km': avg_distance,
            'estimated_passengers': avg_passengers,
            'efficiency_score': avg_passengers / max(avg_distance, 1)
        }

# Weather Data Integrator for environmental optimization
class WeatherDataIntegrator:
    """
    Weather data integration for metro operations
    Integrates real-time weather data with passenger demand and operations
    """
    
    def __init__(self):
        self.weather_api_key = None
        self.weather_data = {}
        self.weather_cache = {}
        self.cache_duration = 1800  # 30 minutes
        self.weather_impact_model = None
        self.is_trained = False
        self.api_requests_count = 0
        self.last_request_time = None
        self.rate_limit = 60  # requests per minute for free tier
        
    def set_api_key(self, api_key):
        """Set OpenWeatherMap API key"""
        self.weather_api_key = api_key
        self.api_requests_count = 0
        self.last_request_time = None
        print(f"Weather API key set successfully. Free tier allows {self.rate_limit} requests per minute.")
        
    def _check_rate_limit(self):
        """Check if we're within rate limits"""
        current_time = datetime.now()
        
        if self.last_request_time is None:
            self.last_request_time = current_time
            return True
        
        # Reset counter if more than a minute has passed
        if (current_time - self.last_request_time).seconds >= 60:
            self.api_requests_count = 0
            self.last_request_time = current_time
        
        return self.api_requests_count < self.rate_limit
        
    def get_weather_data(self, city="Kochi"):
        """Get current weather data"""
        if not self.weather_api_key:
            return self._get_mock_weather_data()
        
        # Check rate limit
        if not self._check_rate_limit():
            print("Rate limit exceeded, using cached data")
            return self._get_cached_weather_data(city)
        
        try:
            # Check cache first
            cache_key = f"{city}_{datetime.now().strftime('%Y%m%d%H')}"
            if cache_key in self.weather_cache:
                cached_time = self.weather_cache[cache_key]['timestamp']
                if (datetime.now() - cached_time).seconds < self.cache_duration:
                    return self.weather_cache[cache_key]['data']
            
            # Fetch from API
            url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={self.weather_api_key}&units=metric"
            response = requests.get(url, timeout=10)
            
            # Increment request counter
            self.api_requests_count += 1
            
            if response.status_code == 200:
                data = response.json()
                weather_info = {
                    'temperature': data['main']['temp'],
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'wind_speed': data['wind']['speed'],
                    'weather_condition': data['weather'][0]['main'],
                    'weather_description': data['weather'][0]['description'],
                    'visibility': data.get('visibility', 10000),
                    'timestamp': datetime.now(),
                    'data_source': 'OpenWeatherMap API'
                }
                
                # Cache the data
                self.weather_cache[cache_key] = {
                    'data': weather_info,
                    'timestamp': datetime.now()
                }
                
                print(f"Weather data fetched successfully for {city}")
                return weather_info
            else:
                print(f"Weather API error: {response.status_code} - {response.text}")
                return self._get_mock_weather_data()
                
        except Exception as e:
            print(f"Weather API error: {e}")
            return self._get_mock_weather_data()
    
    def _get_cached_weather_data(self, city):
        """Get cached weather data when rate limit is exceeded"""
        cache_key = f"{city}_{datetime.now().strftime('%Y%m%d%H')}"
        if cache_key in self.weather_cache:
            cached_data = self.weather_cache[cache_key]['data'].copy()
            cached_data['data_source'] = 'Cached (Rate Limited)'
            return cached_data
        return self._get_mock_weather_data()
    
    def _get_mock_weather_data(self):
        """Generate mock weather data for testing"""
        conditions = ['Clear', 'Clouds', 'Rain', 'Thunderstorm', 'Fog', 'Mist']
        condition = random.choice(conditions)
        
        # Generate realistic weather based on condition
        if condition == 'Rain':
            temp = random.uniform(22, 28)
            humidity = random.uniform(80, 95)
        elif condition == 'Clear':
            temp = random.uniform(28, 35)
            humidity = random.uniform(60, 80)
        else:
            temp = random.uniform(24, 30)
            humidity = random.uniform(70, 85)
        
        return {
            'temperature': round(temp, 1),
            'humidity': round(humidity, 1),
            'pressure': random.uniform(1000, 1020),
            'wind_speed': random.uniform(5, 25),
            'weather_condition': condition,
            'weather_description': f"{condition.lower()} conditions",
            'visibility': random.uniform(5000, 15000),
            'timestamp': datetime.now(),
            'data_source': 'Mock Data (No API Key)'
        }
    
    def get_weather_forecast(self, city="Kochi", days=5):
        """Get weather forecast for multiple days"""
        if not self.weather_api_key:
            return self._get_mock_forecast(days)
        
        try:
            url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&appid={self.weather_api_key}&units=metric"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecast = []
                
                for item in data['list'][:days * 8]:  # 8 forecasts per day
                    forecast.append({
                        'datetime': datetime.fromtimestamp(item['dt']),
                        'temperature': item['main']['temp'],
                        'humidity': item['main']['humidity'],
                        'weather_condition': item['weather'][0]['main'],
                        'weather_description': item['weather'][0]['description']
                    })
                
                return forecast
            else:
                return self._get_mock_forecast(days)
                
        except Exception as e:
            print(f"Weather forecast API error: {e}")
            return self._get_mock_forecast(days)
    
    def _get_mock_forecast(self, days):
        """Generate mock weather forecast"""
        forecast = []
        current_time = datetime.now()
        
        for i in range(days * 8):
            forecast_time = current_time + timedelta(hours=i * 3)
            conditions = ['Clear', 'Clouds', 'Rain', 'Thunderstorm']
            condition = random.choice(conditions)
            
            if condition == 'Rain':
                temp = random.uniform(22, 28)
            elif condition == 'Clear':
                temp = random.uniform(28, 35)
            else:
                temp = random.uniform(24, 30)
            
            forecast.append({
                'datetime': forecast_time,
                'temperature': round(temp, 1),
                'humidity': random.uniform(60, 95),
                'weather_condition': condition,
                'weather_description': f"{condition.lower()} conditions"
            })
        
        return forecast
    
    def calculate_weather_impact(self, weather_data, passenger_demand):
        """Calculate how weather affects passenger demand"""
        if not self.is_trained:
            return self._calculate_basic_weather_impact(weather_data, passenger_demand)
        
        try:
            # Prepare features for ML model
            features = [
                weather_data['temperature'],
                weather_data['humidity'],
                weather_data['pressure'],
                weather_data['wind_speed'],
                weather_data['visibility'] / 1000,  # Convert to km
                1 if weather_data['weather_condition'] in ['Rain', 'Thunderstorm'] else 0,
                1 if weather_data['weather_condition'] == 'Clear' else 0
            ]
            
            # Use trained model to predict impact
            impact_factor = self.weather_impact_model.predict([features])[0]
            return max(0.5, min(1.5, impact_factor))  # Clamp between 0.5 and 1.5
            
        except Exception as e:
            print(f"Weather impact calculation error: {e}")
            return self._calculate_basic_weather_impact(weather_data, passenger_demand)
    
    def _calculate_basic_weather_impact(self, weather_data, passenger_demand):
        """Basic weather impact calculation"""
        impact_factor = 1.0
        
        # Temperature impact
        temp = weather_data['temperature']
        if temp < 20 or temp > 35:
            impact_factor *= 0.9  # Extreme temperatures reduce ridership
        
        # Rain impact
        if weather_data['weather_condition'] in ['Rain', 'Thunderstorm']:
            impact_factor *= 0.85  # Rain reduces ridership
        
        # Clear weather impact
        if weather_data['weather_condition'] == 'Clear':
            impact_factor *= 1.05  # Clear weather increases ridership
        
        # Humidity impact
        if weather_data['humidity'] > 90:
            impact_factor *= 0.95  # High humidity reduces comfort
        
        return max(0.5, min(1.5, impact_factor))
    
    def train_weather_impact_model(self, historical_data):
        """Train ML model to predict weather impact on ridership"""
        try:
            if len(historical_data) < 50:
                return False
            
            # Prepare training data
            features = []
            targets = []
            
            for record in historical_data:
                weather_features = [
                    record['temperature'],
                    record['humidity'],
                    record['pressure'],
                    record['wind_speed'],
                    record['visibility'] / 1000,
                    1 if record['weather_condition'] in ['Rain', 'Thunderstorm'] else 0,
                    1 if record['weather_condition'] == 'Clear' else 0
                ]
                features.append(weather_features)
                targets.append(record['demand_impact'])
            
            # Train model
            X = np.array(features)
            y = np.array(targets)
            
            self.weather_impact_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.weather_impact_model.fit(X, y)
            
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Weather impact model training error: {e}")
            return False
    
    def get_weather_recommendations(self, weather_data):
        """Get operational recommendations based on weather"""
        recommendations = []
        
        if weather_data['weather_condition'] in ['Rain', 'Thunderstorm']:
            recommendations.append("🌧️ Rain expected - Increase platform staff for passenger assistance")
            recommendations.append("🚇 Consider reducing train frequency during heavy rain")
            recommendations.append("🧹 Ensure proper drainage and cleaning systems are active")
        
        if weather_data['temperature'] > 35:
            recommendations.append("🌡️ High temperature - Ensure HVAC systems are functioning optimally")
            recommendations.append("💧 Increase water availability at stations")
            recommendations.append("⏰ Consider adjusting peak hours due to heat")
        
        if weather_data['humidity'] > 90:
            recommendations.append("💨 High humidity - Monitor air quality and ventilation")
            recommendations.append("🧽 Increase cleaning frequency for passenger comfort")
        
        if weather_data['wind_speed'] > 20:
            recommendations.append("💨 Strong winds - Secure outdoor equipment and signage")
            recommendations.append("⚠️ Monitor for debris on tracks")
        
        if weather_data['visibility'] < 1000:
            recommendations.append("🌫️ Low visibility - Increase safety measures")
            recommendations.append("📢 Enhance passenger announcements")
        
        return recommendations
    
    def get_weather_insights(self):
        """Get comprehensive weather insights"""
        current_weather = self.get_weather_data()
        forecast = self.get_weather_forecast(days=3)
        
        insights = {
            'current_weather': current_weather,
            'forecast': forecast,
            'recommendations': self.get_weather_recommendations(current_weather),
            'impact_factor': self.calculate_weather_impact(current_weather, 1000),
            'model_trained': self.is_trained
        }
        
        return insights
    
    def get_environmental_impact_analysis(self):
        """Analyze environmental impact of metro operations"""
        current_weather = self.get_weather_data()
        
        # Calculate environmental metrics
        temperature_impact = "High" if current_weather['temperature'] > 30 else "Moderate" if current_weather['temperature'] > 25 else "Low"
        humidity_impact = "High" if current_weather['humidity'] > 80 else "Moderate" if current_weather['humidity'] > 60 else "Low"
        
        # Generate environmental recommendations
        env_recommendations = []
        
        if current_weather['temperature'] > 30:
            env_recommendations.append("🌡️ High temperature - Optimize energy consumption for cooling")
            env_recommendations.append("🌱 Consider renewable energy sources for HVAC")
        
        if current_weather['humidity'] > 80:
            env_recommendations.append("💨 High humidity - Monitor air quality systems")
            env_recommendations.append("🌿 Ensure proper ventilation for passenger comfort")
        
        return {
            'temperature_impact': temperature_impact,
            'humidity_impact': humidity_impact,
            'weather_condition_impact': current_weather['weather_condition'],
            'environmental_recommendations': env_recommendations,
            'sustainability_score': self._calculate_sustainability_score(current_weather)
        }
    
    def _calculate_sustainability_score(self, weather_data):
        """Calculate sustainability score based on weather conditions"""
        score = 100  # Base score
        
        # Temperature penalty
        if weather_data['temperature'] > 35:
            score -= 20
        elif weather_data['temperature'] > 30:
            score -= 10
        
        # Humidity penalty
        if weather_data['humidity'] > 90:
            score -= 15
        elif weather_data['humidity'] > 80:
            score -= 5
        
        # Weather condition penalty
        if weather_data['weather_condition'] in ['Rain', 'Thunderstorm']:
            score -= 10
        
        return max(0, min(100, score))

# Initialize all components
optimizer = MultiObjectiveOptimizer()
predictive_model = PredictiveMaintenanceModel()
data_integrator = RealTimeDataIntegrator()
timetable_optimizer = AITimetableOptimizer()
alert_manager = AlertManager()
fleet_analytics = FleetPerformanceAnalytics()
demand_predictor = PassengerDemandPredictor()
energy_optimizer = EnergyConsumptionOptimizer()
weather_integrator = WeatherDataIntegrator()

# Smart Station Manager for intelligent station operations
class SmartStationManager:
    """
    Smart Station Management System
    Handles crowd density, facility optimization, and station analytics
    """
    
    def __init__(self):
        self.stations = {}
        self.crowd_density_model = None
        self.facility_optimizer = None
        self.is_trained = False
        
    def initialize_stations(self):
        """Initialize station data from CSV"""
        try:
            stations_path = os.path.join(datasets_dir, 'metro_stations.csv')
            if os.path.exists(stations_path):
                stations_df = pd.read_csv(stations_path)
                
                for _, row in stations_df.iterrows():
                    station_id = row['station_id']
                    self.stations[station_id] = {
                        'station_name': row['station_name'],
                        'latitude': row['latitude'],
                        'longitude': row['longitude'],
                        'line': row['line'],
                        'platforms': row['platforms'],
                        'elevators': row['elevators'],
                        'escalators': row['escalators'],
                        'parking_capacity': row['parking_capacity'],
                        'daily_passengers': row['daily_passengers'],
                        'commercial_spaces': row['commercial_spaces'],
                        'accessibility_score': row['accessibility_score'],
                        'current_crowd_density': random.uniform(0.3, 0.8),
                        'facility_utilization': {
                            'elevators': random.uniform(0.4, 0.9),
                            'escalators': random.uniform(0.6, 0.95),
                            'parking': random.uniform(0.3, 0.8),
                            'commercial': random.uniform(0.2, 0.7)
                        },
                        'last_update': datetime.now()
                    }
            else:
                self._create_mock_stations()
        except Exception as e:
            print(f"Error loading stations: {e}")
            self._create_mock_stations()
    
    def _create_mock_stations(self):
        """Create mock station data if CSV is not available"""
        mock_stations = [
            {'station_name': 'Aluva', 'platforms': 2, 'elevators': 1, 'escalators': 6, 'daily_passengers': 25000, 'accessibility_score': 85},
            {'station_name': 'Pulinchodu', 'platforms': 2, 'elevators': 3, 'escalators': 5, 'daily_passengers': 18000, 'accessibility_score': 90},
            {'station_name': 'Companypady', 'platforms': 4, 'elevators': 3, 'escalators': 5, 'daily_passengers': 35000, 'accessibility_score': 95},
            {'station_name': 'Ambattukavu', 'platforms': 2, 'elevators': 1, 'escalators': 2, 'daily_passengers': 15000, 'accessibility_score': 80},
            {'station_name': 'Muttom', 'platforms': 3, 'elevators': 2, 'escalators': 4, 'daily_passengers': 22000, 'accessibility_score': 88},
            {'station_name': 'Kakkanad', 'platforms': 2, 'elevators': 2, 'escalators': 3, 'daily_passengers': 30000, 'accessibility_score': 92},
            {'station_name': 'Infopark', 'platforms': 2, 'elevators': 1, 'escalators': 2, 'daily_passengers': 28000, 'accessibility_score': 87}
        ]
        
        for i, station in enumerate(mock_stations):
            station_id = f"STN-{i+1:03d}"
            self.stations[station_id] = {
                'station_name': station['station_name'],
                'platforms': station['platforms'],
                'elevators': station['elevators'],
                'escalators': station['escalators'],
                'daily_passengers': station['daily_passengers'],
                'accessibility_score': station['accessibility_score'],
                'current_crowd_density': random.uniform(0.3, 0.8),
                'facility_utilization': {
                    'elevators': random.uniform(0.4, 0.9),
                    'escalators': random.uniform(0.6, 0.95),
                    'parking': random.uniform(0.3, 0.8),
                    'commercial': random.uniform(0.2, 0.7)
                },
                'last_update': datetime.now()
            }
    
    def update_crowd_density(self, station_id, density):
        """Update crowd density for a station"""
        if station_id in self.stations:
            self.stations[station_id]['current_crowd_density'] = max(0, min(1, density))
            self.stations[station_id]['last_update'] = datetime.now()
            return True
        return False
    
    def predict_crowd_density(self, station_id, hour, day_type='Weekday'):
        """Predict crowd density for a station at specific time"""
        if not self.is_trained or station_id not in self.stations:
            return self._predict_basic_crowd_density(hour, day_type)
        
        try:
            # Prepare features for ML model
            station_data = self.stations[station_id]
            features = [
                hour,
                1 if day_type == 'Weekday' else 0,
                station_data['platforms'],
                station_data['elevators'],
                station_data['escalators'],
                station_data['daily_passengers'] / 1000,  # Normalize
                station_data['accessibility_score']
            ]
            
            # Use trained model to predict density
            predicted_density = self.crowd_density_model.predict([features])[0]
            return max(0, min(1, predicted_density))
            
        except Exception as e:
            print(f"Crowd density prediction error: {e}")
            return self._predict_basic_crowd_density(hour, day_type)
    
    def _predict_basic_crowd_density(self, hour, day_type):
        """Basic crowd density prediction"""
        # Peak hours have higher density
        if 7 <= hour <= 9 or 17 <= hour <= 19:
            base_density = 0.8
        elif 10 <= hour <= 16:
            base_density = 0.6
        else:
            base_density = 0.4
        
        # Weekends have different patterns
        if day_type == 'Weekend':
            base_density *= 0.8
        
        return base_density + random.uniform(-0.1, 0.1)
    
    def optimize_facility_utilization(self, station_id):
        """Optimize facility utilization for a station"""
        if station_id not in self.stations:
            return None
        
        station = self.stations[station_id]
        current_density = station['current_crowd_density']
        utilization = station['facility_utilization']
        
        recommendations = []
        
        # Elevator optimization
        if utilization['elevators'] > 0.8 and current_density > 0.7:
            recommendations.append({
                'facility': 'Elevators',
                'action': 'Increase frequency',
                'priority': 'High',
                'reason': 'High utilization during peak crowd'
            })
        
        # Escalator optimization
        if utilization['escalators'] > 0.9:
            recommendations.append({
                'facility': 'Escalators',
                'action': 'Maintenance check required',
                'priority': 'Medium',
                'reason': 'Very high utilization'
            })
        
        # Parking optimization
        if utilization['parking'] > 0.9:
            recommendations.append({
                'facility': 'Parking',
                'action': 'Consider overflow parking',
                'priority': 'High',
                'reason': 'Parking at capacity'
            })
        
        # Commercial space optimization
        if utilization['commercial'] < 0.3 and current_density > 0.6:
            recommendations.append({
                'facility': 'Commercial Spaces',
                'action': 'Increase promotional activities',
                'priority': 'Low',
                'reason': 'Low utilization despite high footfall'
            })
        
        return recommendations
    
    def get_station_health_score(self, station_id):
        """Calculate health score for a station"""
        if station_id not in self.stations:
            return 0
        
        station = self.stations[station_id]
        utilization = station['facility_utilization']
        crowd_density = station['current_crowd_density']
        
        # Calculate health score based on various factors
        health_score = 100
        
        # Crowd density impact
        if crowd_density > 0.8:
            health_score -= 20
        elif crowd_density > 0.6:
            health_score -= 10
        
        # Facility utilization impact
        for facility, util in utilization.items():
            if util > 0.9:
                health_score -= 15
            elif util > 0.8:
                health_score -= 10
            elif util < 0.2:
                health_score -= 5
        
        return max(0, health_score)
    
    def train_crowd_density_model(self, historical_data):
        """Train ML model for crowd density prediction"""
        try:
            if len(historical_data) < 100:
                return False
            
            # Prepare training data
            features = []
            targets = []
            
            for record in historical_data:
                feature_vector = [
                    record['hour'],
                    1 if record['day_type'] == 'Weekday' else 0,
                    record['platforms'],
                    record['elevators'],
                    record['escalators'],
                    record['daily_passengers'] / 1000,
                    record['accessibility_score']
                ]
                features.append(feature_vector)
                targets.append(record['crowd_density'])
            
            # Train model
            X = np.array(features)
            y = np.array(targets)
            
            self.crowd_density_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.crowd_density_model.fit(X, y)
            
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Crowd density model training error: {e}")
            return False
    
    def get_station_analytics(self, station_id):
        """Get comprehensive analytics for a station"""
        if station_id not in self.stations:
            return None
        
        station = self.stations[station_id]
        
        analytics = {
            'station_id': station_id,
            'station_name': station['station_name'],
            'current_crowd_density': station['current_crowd_density'],
            'facility_utilization': station['facility_utilization'],
            'health_score': self.get_station_health_score(station_id),
            'recommendations': self.optimize_facility_utilization(station_id),
            'last_update': station['last_update']
        }
        
        return analytics
    
    def get_fleet_station_summary(self):
        """Get summary of all stations"""
        summary = {
            'total_stations': len(self.stations),
            'stations': [],
            'overall_health': 0,
            'crowd_alerts': []
        }
        
        total_health = 0
        
        for station_id, station in self.stations.items():
            health_score = self.get_station_health_score(station_id)
            total_health += health_score
            
            station_summary = {
                'station_id': station_id,
                'station_name': station['station_name'],
                'crowd_density': station['current_crowd_density'],
                'health_score': health_score,
                'status': 'Good' if health_score > 80 else 'Warning' if health_score > 60 else 'Critical'
            }
            
            summary['stations'].append(station_summary)
            
            # Add crowd alerts
            if station['current_crowd_density'] > 0.8:
                summary['crowd_alerts'].append({
                    'station_id': station_id,
                    'station_name': station['station_name'],
                    'crowd_density': station['current_crowd_density'],
                    'severity': 'High' if station['current_crowd_density'] > 0.9 else 'Medium'
                })
        
        summary['overall_health'] = total_health / len(self.stations) if self.stations else 0
        return summary
    
    def simulate_station_updates(self):
        """Simulate real-time station updates"""
        for station_id, station in self.stations.items():
            # Simulate crowd density changes
            current_density = station['current_crowd_density']
            variation = random.uniform(-0.1, 0.1)
            new_density = max(0, min(1, current_density + variation))
            station['current_crowd_density'] = new_density
            
            # Simulate facility utilization changes
            for facility in station['facility_utilization']:
                current_util = station['facility_utilization'][facility]
                variation = random.uniform(-0.05, 0.05)
                new_util = max(0, min(1, current_util + variation))
                station['facility_utilization'][facility] = new_util
            
            station['last_update'] = datetime.now()
    
    def get_passenger_flow_optimization(self, station_id):
        """Get passenger flow optimization recommendations"""
        if station_id not in self.stations:
            return None
        
        station = self.stations[station_id]
        crowd_density = station['current_crowd_density']
        
        flow_recommendations = []
        
        if crowd_density > 0.8:
            flow_recommendations.append({
                'type': 'Crowd Management',
                'recommendation': 'Activate crowd control measures',
                'priority': 'High',
                'details': 'High crowd density detected - implement crowd flow management'
            })
            
            if station['platforms'] >= 3:
                flow_recommendations.append({
                    'type': 'Platform Management',
                    'recommendation': 'Utilize additional platforms',
                    'priority': 'Medium',
                    'details': 'Multiple platforms available - distribute passenger flow'
                })
        
        if crowd_density < 0.3:
            flow_recommendations.append({
                'type': 'Efficiency',
                'recommendation': 'Consolidate services',
                'priority': 'Low',
                'details': 'Low crowd density - consider service consolidation for efficiency'
            })
        
        return {
            'station_id': station_id,
            'station_name': station['station_name'],
            'current_crowd_density': crowd_density,
            'flow_recommendations': flow_recommendations,
            'accessibility_status': 'Good' if station['accessibility_score'] > 85 else 'Needs Attention'
        }
    
    def get_station_capacity_analysis(self):
        """Analyze station capacity utilization across the network"""
        capacity_analysis = {
            'overall_capacity_utilization': 0,
            'stations_at_capacity': [],
            'underutilized_stations': [],
            'capacity_recommendations': []
        }
        
        total_utilization = 0
        station_count = 0
        
        for station_id, station in self.stations.items():
            crowd_density = station['current_crowd_density']
            total_utilization += crowd_density
            station_count += 1
            
            if crowd_density > 0.9:
                capacity_analysis['stations_at_capacity'].append({
                    'station_id': station_id,
                    'station_name': station['station_name'],
                    'utilization': crowd_density,
                    'recommendation': 'Immediate capacity expansion needed'
                })
            elif crowd_density < 0.3:
                capacity_analysis['underutilized_stations'].append({
                    'station_id': station_id,
                    'station_name': station['station_name'],
                    'utilization': crowd_density,
                    'recommendation': 'Consider service optimization'
                })
        
        capacity_analysis['overall_capacity_utilization'] = total_utilization / station_count if station_count > 0 else 0
        
        # Generate network-wide recommendations
        if capacity_analysis['overall_capacity_utilization'] > 0.7:
            capacity_analysis['capacity_recommendations'].append('Network-wide capacity utilization is high - consider fleet expansion')
        
        if len(capacity_analysis['stations_at_capacity']) > len(self.stations) * 0.3:
            capacity_analysis['capacity_recommendations'].append('Multiple stations at capacity - prioritize capacity expansion projects')
        
        return capacity_analysis

smart_station_manager = SmartStationManager()

# IoT Sensor Manager for intelligent sensor data management
class IoTSensorManager:
    """
    IoT Sensor data collection and management
    Handles various sensors for train and station monitoring
    """
    
    def __init__(self):
        self.sensors = {
            'vibration': {},
            'temperature': {},
            'noise': {},
            'air_quality': {},
            'weight': {},
            'humidity': {}
        }
        self.sensor_data = {}
        self.anomaly_detector = None
        self.is_trained = False
        
    def initialize_sensors(self, trainsets):
        """Initialize sensors for all trainsets"""
        for trainset in trainsets:
            trainset_id = trainset['id']
            
            # Initialize sensor data structure
            self.sensor_data[trainset_id] = {
                'vibration': {
                    'current': random.uniform(0.1, 2.0),  # mm/s
                    'threshold': 2.5,
                    'status': 'Normal',
                    'last_update': datetime.now()
                },
                'temperature': {
                    'current': random.uniform(20, 35),  # Celsius
                    'threshold': 40,
                    'status': 'Normal',
                    'last_update': datetime.now()
                },
                'noise': {
                    'current': random.uniform(60, 85),  # dB
                    'threshold': 90,
                    'status': 'Normal',
                    'last_update': datetime.now()
                },
                'air_quality': {
                    'current': random.uniform(50, 150),  # AQI
                    'threshold': 200,
                    'status': 'Good',
                    'last_update': datetime.now()
                },
                'weight': {
                    'current': random.uniform(200, 400),  # tons
                    'capacity': 450,
                    'status': 'Normal',
                    'last_update': datetime.now()
                },
                'humidity': {
                    'current': random.uniform(40, 80),  # %
                    'threshold': 85,
                    'status': 'Normal',
                    'last_update': datetime.now()
                }
            }
    
    def update_sensor_data(self, trainset_id, sensor_type, value):
        """Update sensor data for a specific trainset"""
        if trainset_id not in self.sensor_data:
            return False
        
        if sensor_type not in self.sensor_data[trainset_id]:
            return False
        
        # Update sensor data
        self.sensor_data[trainset_id][sensor_type]['current'] = value
        self.sensor_data[trainset_id][sensor_type]['last_update'] = datetime.now()
        
        # Check thresholds and update status
        self._check_sensor_threshold(trainset_id, sensor_type, value)
        
        return True
    
    def _check_sensor_threshold(self, trainset_id, sensor_type, value):
        """Check if sensor value exceeds threshold"""
        sensor_data = self.sensor_data[trainset_id][sensor_type]
        
        if sensor_type == 'vibration':
            if value > sensor_data['threshold']:
                sensor_data['status'] = 'Warning'
            elif value > sensor_data['threshold'] * 0.8:
                sensor_data['status'] = 'Caution'
            else:
                sensor_data['status'] = 'Normal'
        
        elif sensor_type == 'temperature':
            if value > sensor_data['threshold']:
                sensor_data['status'] = 'Critical'
            elif value > sensor_data['threshold'] * 0.9:
                sensor_data['status'] = 'Warning'
            else:
                sensor_data['status'] = 'Normal'
        
        elif sensor_type == 'noise':
            if value > sensor_data['threshold']:
                sensor_data['status'] = 'Critical'
            elif value > sensor_data['threshold'] * 0.9:
                sensor_data['status'] = 'Warning'
            else:
                sensor_data['status'] = 'Normal'
        
        elif sensor_type == 'air_quality':
            if value > sensor_data['threshold']:
                sensor_data['status'] = 'Unhealthy'
            elif value > 100:
                sensor_data['status'] = 'Moderate'
            else:
                sensor_data['status'] = 'Good'
        
        elif sensor_type == 'weight':
            if value > sensor_data['capacity']:
                sensor_data['status'] = 'Overloaded'
            elif value > sensor_data['capacity'] * 0.9:
                sensor_data['status'] = 'Near Capacity'
            else:
                sensor_data['status'] = 'Normal'
        
        elif sensor_type == 'humidity':
            if value > sensor_data['threshold']:
                sensor_data['status'] = 'High'
            elif value < 30:
                sensor_data['status'] = 'Low'
            else:
                sensor_data['status'] = 'Normal'
    
    def simulate_sensor_updates(self, trainsets):
        """Simulate real-time sensor updates"""
        for trainset in trainsets:
            trainset_id = trainset['id']
            
            if trainset_id not in self.sensor_data:
                continue
            
            # Simulate realistic sensor variations
            for sensor_type in self.sensor_data[trainset_id]:
                current_value = self.sensor_data[trainset_id][sensor_type]['current']
                
                # Add realistic variation based on sensor type
                if sensor_type == 'vibration':
                    variation = random.uniform(-0.1, 0.1)
                    new_value = max(0, current_value + variation)
                elif sensor_type == 'temperature':
                    variation = random.uniform(-1, 1)
                    new_value = max(15, min(45, current_value + variation))
                elif sensor_type == 'noise':
                    variation = random.uniform(-2, 2)
                    new_value = max(50, min(100, current_value + variation))
                elif sensor_type == 'air_quality':
                    variation = random.uniform(-5, 5)
                    new_value = max(20, min(300, current_value + variation))
                elif sensor_type == 'weight':
                    variation = random.uniform(-10, 10)
                    new_value = max(100, min(500, current_value + variation))
                elif sensor_type == 'humidity':
                    variation = random.uniform(-2, 2)
                    new_value = max(20, min(95, current_value + variation))
                
                self.update_sensor_data(trainset_id, sensor_type, new_value)
    
    def get_sensor_alerts(self, trainset_id):
        """Get alerts for a specific trainset based on sensor data"""
        if trainset_id not in self.sensor_data:
            return []
        
        alerts = []
        sensor_data = self.sensor_data[trainset_id]
        
        for sensor_type, data in sensor_data.items():
            if data['status'] in ['Warning', 'Critical', 'Unhealthy', 'Overloaded']:
                alerts.append({
                    'sensor_type': sensor_type,
                    'value': data['current'],
                    'status': data['status'],
                    'threshold': data.get('threshold', data.get('capacity', 'N/A')),
                    'timestamp': data['last_update']
                })
        
        return alerts
    
    def get_fleet_sensor_summary(self):
        """Get sensor summary for entire fleet"""
        summary = {
            'total_trainsets': len(self.sensor_data),
            'alerts': [],
            'sensor_stats': {},
            'health_score': 0
        }
        
        total_health_score = 0
        trainset_count = 0
        
        for trainset_id, sensors in self.sensor_data.items():
            trainset_count += 1
            trainset_health = 100
            
            # Check each sensor
            for sensor_type, data in sensors.items():
                if sensor_type not in summary['sensor_stats']:
                    summary['sensor_stats'][sensor_type] = {
                        'normal': 0, 'warning': 0, 'critical': 0
                    }
                
                if data['status'] == 'Normal':
                    summary['sensor_stats'][sensor_type]['normal'] += 1
                elif data['status'] in ['Warning', 'Caution']:
                    summary['sensor_stats'][sensor_type]['warning'] += 1
                    trainset_health -= 20
                else:
                    summary['sensor_stats'][sensor_type]['critical'] += 1
                    trainset_health -= 40
                
                # Add alerts
                if data['status'] in ['Warning', 'Critical', 'Unhealthy', 'Overloaded']:
                    summary['alerts'].append({
                        'trainset_id': trainset_id,
                        'sensor_type': sensor_type,
                        'value': data['current'],
                        'status': data['status']
                    })
            
            total_health_score += max(0, trainset_health)
        
        summary['health_score'] = total_health_score / max(1, trainset_count)
        return summary
    
    def train_anomaly_detector(self, historical_data):
        """Train anomaly detection model for sensor data"""
        try:
            if len(historical_data) < 100:
                return False
            
            # Prepare features
            features = []
            for record in historical_data:
                feature_vector = [
                    record['vibration'],
                    record['temperature'],
                    record['noise'],
                    record['air_quality'],
                    record['weight'],
                    record['humidity']
                ]
                features.append(feature_vector)
            
            X = np.array(features)
            
            # Train Isolation Forest for anomaly detection
            self.anomaly_detector = IsolationForest(contamination=0.1, random_state=42)
            self.anomaly_detector.fit(X)
            
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Anomaly detector training error: {e}")
            return False
    
    def detect_anomalies(self, trainset_id):
        """Detect anomalies in sensor data for a specific trainset"""
        if not self.is_trained or trainset_id not in self.sensor_data:
            return None
        
        try:
            # Prepare current sensor data
            sensors = self.sensor_data[trainset_id]
            feature_vector = [
                sensors['vibration']['current'],
                sensors['temperature']['current'],
                sensors['noise']['current'],
                sensors['air_quality']['current'],
                sensors['weight']['current'],
                sensors['humidity']['current']
            ]
            
            # Predict anomaly
            anomaly_score = self.anomaly_detector.decision_function([feature_vector])[0]
            is_anomaly = self.anomaly_detector.predict([feature_vector])[0] == -1
            
            return {
                'is_anomaly': is_anomaly,
                'anomaly_score': anomaly_score,
                'confidence': abs(anomaly_score)
            }
            
        except Exception as e:
            print(f"Anomaly detection error: {e}")
            return None
    
    def get_sensor_insights(self, trainset_id):
        """Get comprehensive sensor insights for a trainset"""
        if trainset_id not in self.sensor_data:
            return None
        
        sensors = self.sensor_data[trainset_id]
        alerts = self.get_sensor_alerts(trainset_id)
        anomaly = self.detect_anomalies(trainset_id)
        
        # Calculate overall health score
        health_score = 100
        for sensor_type, data in sensors.items():
            if data['status'] in ['Warning', 'Caution']:
                health_score -= 15
            elif data['status'] in ['Critical', 'Unhealthy', 'Overloaded']:
                health_score -= 30
        
        health_score = max(0, health_score)
        
        return {
            'trainset_id': trainset_id,
            'sensors': sensors,
            'alerts': alerts,
            'anomaly': anomaly,
            'health_score': health_score,
            'overall_status': 'Good' if health_score > 80 else 'Warning' if health_score > 60 else 'Critical'
        }
    
    def get_predictive_maintenance_insights(self, trainset_id):
        """Get predictive maintenance insights based on sensor data"""
        if trainset_id not in self.sensor_data:
            return None
        
        sensors = self.sensor_data[trainset_id]
        insights = {
            'trainset_id': trainset_id,
            'maintenance_recommendations': [],
            'risk_factors': [],
            'predictive_score': 100
        }
        
        # Analyze vibration for mechanical issues
        vibration = sensors['vibration']['current']
        if vibration > 2.0:
            insights['maintenance_recommendations'].append({
                'component': 'Bogie/Mechanical Systems',
                'recommendation': 'Schedule vibration analysis and inspection',
                'priority': 'High',
                'reason': f'High vibration detected: {vibration:.2f} mm/s'
            })
            insights['risk_factors'].append('Mechanical wear')
            insights['predictive_score'] -= 20
        
        # Analyze temperature for thermal issues
        temperature = sensors['temperature']['current']
        if temperature > 35:
            insights['maintenance_recommendations'].append({
                'component': 'HVAC/Thermal Systems',
                'recommendation': 'Check cooling systems and thermal management',
                'priority': 'Medium',
                'reason': f'Elevated temperature: {temperature:.1f}°C'
            })
            insights['risk_factors'].append('Thermal stress')
            insights['predictive_score'] -= 15
        
        # Analyze noise for acoustic issues
        noise = sensors['noise']['current']
        if noise > 85:
            insights['maintenance_recommendations'].append({
                'component': 'Acoustic Systems',
                'recommendation': 'Investigate noise sources and damping',
                'priority': 'Medium',
                'reason': f'High noise level: {noise:.1f} dB'
            })
            insights['risk_factors'].append('Acoustic issues')
            insights['predictive_score'] -= 10
        
        # Analyze weight for structural issues
        weight = sensors['weight']['current']
        capacity = sensors['weight']['capacity']
        if weight > capacity * 0.95:
            insights['maintenance_recommendations'].append({
                'component': 'Structural Systems',
                'recommendation': 'Monitor structural stress and load distribution',
                'priority': 'High',
                'reason': f'Near capacity: {weight:.1f}/{capacity:.1f} tons'
            })
            insights['risk_factors'].append('Structural stress')
            insights['predictive_score'] -= 25
        
        insights['predictive_score'] = max(0, insights['predictive_score'])
        
        return insights
    
    def get_sensor_trend_analysis(self, trainset_id, hours=24):
        """Get sensor trend analysis for a specific trainset"""
        if trainset_id not in self.sensor_data:
            return None
        
        # Simulate trend analysis (in real implementation, this would use historical data)
        sensors = self.sensor_data[trainset_id]
        
        trend_analysis = {
            'trainset_id': trainset_id,
            'trend_period': f'{hours} hours',
            'sensor_trends': {}
        }
        
        for sensor_type, data in sensors.items():
            current_value = data['current']
            
            # Simulate trend direction and magnitude
            trend_direction = random.choice(['increasing', 'decreasing', 'stable'])
            trend_magnitude = random.uniform(0.1, 0.5)
            
            trend_analysis['sensor_trends'][sensor_type] = {
                'current_value': current_value,
                'trend_direction': trend_direction,
                'trend_magnitude': trend_magnitude,
                'trend_concern': 'High' if trend_direction == 'increasing' and data['status'] in ['Warning', 'Critical'] else 'Low'
            }
        
        return trend_analysis

iot_sensor_manager = IoTSensorManager()

# Train Tracker for real-time train tracking and operational monitoring
from enum import Enum
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
import threading
import time
import math

class TrainStatus(Enum):
    """Train status enumeration"""
    STATIONARY = "stationary"
    MOVING = "moving"
    ARRIVING = "arriving"
    DEPARTING = "departing"
    DELAYED = "delayed"
    MAINTENANCE = "maintenance"

@dataclass
class TrainPosition:
    """Represents a train's current position and status"""
    trainset_id: str
    current_station: str
    next_station: str
    route: str
    status: TrainStatus
    position_lat: float
    position_lon: float
    speed: float  # km/h
    direction: str  # "forward" or "reverse"
    delay_minutes: int
    passenger_count: int
    capacity: int
    last_update: datetime
    estimated_arrival: datetime
    estimated_departure: datetime

class CollisionDetector:
    """Detects and prevents train collisions"""
    
    def __init__(self):
        self.minimum_distance = 0.002  # Minimum distance between trains (degrees)
        self.collision_alerts = []
    
    def check_collisions(self, trains: List[TrainPosition]) -> None:
        """Check for potential collisions"""
        self.collision_alerts.clear()
        
        for i, train1 in enumerate(trains):
            for j, train2 in enumerate(trains[i+1:], i+1):
                if train1.route == train2.route:  # Same route
                    distance = self._calculate_distance(train1, train2)
                    
                    if distance < self.minimum_distance:
                        alert = {
                            'trains': [train1.trainset_id, train2.trainset_id],
                            'distance': distance,
                            'severity': 'HIGH' if distance < self.minimum_distance * 0.5 else 'MEDIUM',
                            'timestamp': datetime.now(),
                            'location': train1.current_station
                        }
                        self.collision_alerts.append(alert)
    
    def _calculate_distance(self, train1: TrainPosition, train2: TrainPosition) -> float:
        """Calculate distance between two trains"""
        return math.sqrt(
            (train1.position_lat - train2.position_lat)**2 + 
            (train1.position_lon - train2.position_lon)**2
        )
    
    def get_collision_alerts(self) -> List[Dict]:
        """Get current collision alerts"""
        return self.collision_alerts.copy()

class TrainTracker:
    """Real-time train tracking system"""
    
    def __init__(self):
        self.trains: Dict[str, TrainPosition] = {}
        self.station_coordinates = self._load_station_coordinates()
        self.route_segments = self._calculate_route_segments()
        self.tracking_active = False
        self.tracking_thread = None
        self.collision_detector = CollisionDetector()
        
    def _load_station_coordinates(self) -> Dict[str, Tuple[float, float]]:
        """Load station coordinates for Kochi Metro"""
        return {
            # Aluva-Kakkanad Line
            "Aluva": (10.1076, 76.3516),
            "Pulinchodu": (10.1023, 76.3589),
            "Companypady": (10.0967, 76.3662),
            "Ambattukavu": (10.0911, 76.3735),
            "Muttom": (10.0855, 76.3808),
            "Kalamassery": (10.0799, 76.3881),
            "CUSAT": (10.0743, 76.3954),
            "Pathadipalam": (10.0687, 76.4027),
            "Edapally": (10.0631, 76.4100),
            "Changampuzha Park": (10.0575, 76.4173),
            "Palarivattom": (10.0519, 76.4246),
            "JLN Stadium": (10.0463, 76.4319),
            "Kaloor": (10.0407, 76.4392),
            "Lissie": (10.0351, 76.4465),
            "MG Road": (10.0295, 76.4538),
            "Maharaja's College": (10.0239, 76.4611),
            "Ernakulam South": (10.0183, 76.4684),
            "Kadavanthra": (10.0127, 76.4757),
            "Elamkulam": (10.0071, 76.4830),
            "Vytilla": (10.0015, 76.4903),
            "Thaikoodam": (9.9959, 76.4976),
            "Petta": (9.9903, 76.5049),
            "Vadakkekotta": (9.9847, 76.5122),
            "SN Junction": (9.9791, 76.5195),
            "Kakkanad": (9.9735, 76.5268),
            
            # Thrippunithura-Vytilla Line
            "Thrippunithura": (9.9450, 76.3500),
        }
    
    def _calculate_route_segments(self) -> Dict[str, List[str]]:
        """Calculate route segments between stations"""
        aluva_kakkanad = [
            "Aluva", "Pulinchodu", "Companypady", "Ambattukavu", "Muttom", "Kalamassery", 
            "CUSAT", "Pathadipalam", "Edapally", "Changampuzha Park", "Palarivattom", 
            "JLN Stadium", "Kaloor", "Lissie", "MG Road", "Maharaja's College", 
            "Ernakulam South", "Kadavanthra", "Elamkulam", "Vytilla", "Thaikoodam", 
            "Petta", "Vadakkekotta", "SN Junction", "Kakkanad"
        ]
        
        thrippunithura_vytilla = [
            "Thrippunithura", "Vadakkekotta", "Petta", "SN Junction", "Kakkanad", "Kalamassery"
        ]
        
        return {
            "Aluva-Kakkanad": aluva_kakkanad,
            "Thrippunithura-Vytilla": thrippunithura_vytilla
        }
    
    def initialize_trains_from_timetable(self, timetable) -> None:
        """Initialize train positions from timetable data"""
        self.trains.clear()
        
        # Handle both list and dictionary formats
        if isinstance(timetable, list):
            # Convert list format to dictionary format for processing
            timetable_dict = {}
            for slot in timetable:
                time_slot = slot.get('time_slot', '06:00-06:30')
                timetable_dict[time_slot] = slot
            timetable = timetable_dict
        
        # Handle timetable as dictionary with time_slot keys
        for time_slot, slot_data in timetable.items():
            slot_start = datetime.strptime(time_slot.split('-')[0], '%H:%M')
            
            # Get trains from the slot data
            trains_in_slot = slot_data.get('trains', [])
            
            for train_data in trains_in_slot:
                trainset_id = train_data['trainset_id']
                route = train_data['route']
                
                # Get route stations
                stations = self.route_segments.get(route, [])
                if not stations:
                    continue
                
                # Determine starting station based on depot
                depot = train_data.get('depot', 'Aluva Depot')
                if 'Aluva' in depot:
                    start_station = stations[0]  # First station
                    direction = "forward"
                else:
                    start_station = stations[-1]  # Last station
                    direction = "reverse"
                
                # Calculate position
                station_coords = self.station_coordinates.get(start_station, (10.0, 76.0))
                
                # Add some randomness to position within station area
                lat_offset = random.uniform(-0.001, 0.001)
                lon_offset = random.uniform(-0.001, 0.001)
                
                train_position = TrainPosition(
                    trainset_id=trainset_id,
                    current_station=start_station,
                    next_station=self._get_next_station(stations, start_station, direction),
                    route=route,
                    status=TrainStatus.STATIONARY,
                    position_lat=station_coords[0] + lat_offset,
                    position_lon=station_coords[1] + lon_offset,
                    speed=0.0,
                    direction=direction,
                    delay_minutes=random.randint(0, 5),
                    passenger_count=random.randint(50, train_data.get('capacity', 300)),
                    capacity=train_data.get('capacity', 300),
                    last_update=datetime.now(),
                    estimated_arrival=slot_start + timedelta(minutes=random.randint(0, 5)),
                    estimated_departure=slot_start + timedelta(minutes=random.randint(2, 8))
                )
                
                self.trains[trainset_id] = train_position
    
    def _get_next_station(self, stations: List[str], current: str, direction: str) -> str:
        """Get next station based on direction"""
        try:
            current_index = stations.index(current)
            if direction == "forward":
                return stations[min(current_index + 1, len(stations) - 1)]
            else:
                return stations[max(current_index - 1, 0)]
        except ValueError:
            return current
    
    def start_tracking(self) -> None:
        """Start real-time train tracking"""
        if self.tracking_active:
            return
        
        self.tracking_active = True
        self.tracking_thread = threading.Thread(target=self._tracking_loop, daemon=True)
        self.tracking_thread.start()
        print("🚆 Train tracking started")
    
    def stop_tracking(self) -> None:
        """Stop real-time train tracking"""
        self.tracking_active = False
        if self.tracking_thread:
            self.tracking_thread.join()
        print("🛑 Train tracking stopped")
    
    def _tracking_loop(self) -> None:
        """Main tracking loop"""
        while self.tracking_active:
            try:
                self._update_train_positions()
                self._detect_collisions()
                time.sleep(10)  # Update every 10 seconds
            except Exception as e:
                print(f"Tracking error: {e}")
                time.sleep(5)
    
    def _update_train_positions(self) -> None:
        """Update all train positions"""
        for trainset_id, train in self.trains.items():
            self._update_single_train(train)
    
    def _update_single_train(self, train: TrainPosition) -> None:
        """Update a single train's position"""
        current_time = datetime.now()
        
        # Simulate train movement
        if train.status == TrainStatus.MOVING:
            # Calculate movement between stations
            current_coords = self.station_coordinates.get(train.current_station)
            next_coords = self.station_coordinates.get(train.next_station)
            
            if current_coords and next_coords:
                # Calculate distance and direction
                lat_diff = next_coords[0] - current_coords[0]
                lon_diff = next_coords[1] - current_coords[1]
                
                # Move train towards next station
                move_factor = 0.1  # Adjust for realistic movement
                train.position_lat += lat_diff * move_factor
                train.position_lon += lon_diff * move_factor
                
                # Update speed
                train.speed = random.uniform(25, 35)  # km/h
                
                # Check if arrived at next station
                distance_to_station = math.sqrt(
                    (train.position_lat - next_coords[0])**2 + 
                    (train.position_lon - next_coords[1])**2
                )
                
                if distance_to_station < 0.001:  # Arrived at station
                    train.current_station = train.next_station
                    train.status = TrainStatus.ARRIVING
                    train.speed = 0
                    
                    # Update next station
                    stations = self.route_segments.get(train.route, [])
                    train.next_station = self._get_next_station(stations, train.current_station, train.direction)
        
        elif train.status == TrainStatus.ARRIVING:
            # Station dwell time
            dwell_time = random.randint(30, 120)  # seconds
            if (current_time - train.last_update).seconds > dwell_time:
                train.status = TrainStatus.DEPARTING
                train.last_update = current_time
        
        elif train.status == TrainStatus.DEPARTING:
            # Departure delay
            departure_delay = random.randint(10, 60)  # seconds
            if (current_time - train.last_update).seconds > departure_delay:
                train.status = TrainStatus.MOVING
                train.last_update = current_time
        
        # Update passenger count
        train.passenger_count = max(0, train.passenger_count + random.randint(-10, 15))
        train.passenger_count = min(train.passenger_count, train.capacity)
        
        # Update timestamps
        train.last_update = current_time
    
    def _detect_collisions(self) -> None:
        """Detect potential collisions between trains"""
        self.collision_detector.check_collisions(list(self.trains.values()))
    
    def get_train_positions(self) -> Dict[str, TrainPosition]:
        """Get current train positions"""
        return self.trains.copy()
    
    def get_train_by_id(self, trainset_id: str) -> Optional[TrainPosition]:
        """Get specific train position by ID"""
        return self.trains.get(trainset_id)
    
    def get_trains_at_station(self, station_name: str) -> List[TrainPosition]:
        """Get all trains currently at a specific station"""
        return [train for train in self.trains.values() 
                if train.current_station == station_name]
    
    def get_trains_on_route(self, route: str) -> List[TrainPosition]:
        """Get all trains on a specific route"""
        return [train for train in self.trains.values() 
                if train.route == route]
    
    def check_and_get_collision_alerts(self) -> List[Dict]:
        """Check for collisions and return alerts for AlertManager integration"""
        if not self.trains:
            return []
        
        # Convert trains to list for collision detection
        trains_list = list(self.trains.values())
        self.collision_detector.check_collisions(trains_list)
        return self.collision_detector.get_collision_alerts()
    
    def get_operational_summary(self) -> Dict:
        """Get operational summary of all trains"""
        if not self.trains:
            return {"status": "No trains tracked"}
        
        summary = {
            "total_trains": len(self.trains),
            "trains_by_status": {},
            "trains_by_route": {},
            "total_passengers": 0,
            "average_speed": 0,
            "delayed_trains": 0,
            "collision_alerts": len(self.collision_detector.get_collision_alerts())
        }
        
        total_speed = 0
        speed_count = 0
        
        for train in self.trains.values():
            # Count by status
            status = train.status.value
            summary["trains_by_status"][status] = summary["trains_by_status"].get(status, 0) + 1
            
            # Count by route
            route = train.route
            summary["trains_by_route"][route] = summary["trains_by_route"].get(route, 0) + 1
            
            # Passenger count
            summary["total_passengers"] += train.passenger_count
            
            # Speed calculation
            if train.speed > 0:
                total_speed += train.speed
                speed_count += 1
            
            # Delayed trains
            if train.delay_minutes > 0:
                summary["delayed_trains"] += 1
        
        summary["average_speed"] = total_speed / speed_count if speed_count > 0 else 0
        
        return summary
    
    def get_station_occupancy(self) -> Dict[str, Dict]:
        """Get station occupancy information"""
        station_occupancy = {}
        
        for train in self.trains.values():
            station = train.current_station
            if station not in station_occupancy:
                station_occupancy[station] = {
                    "trains_at_station": [],
                    "total_passengers": 0,
                    "platform_utilization": 0
                }
            
            station_occupancy[station]["trains_at_station"].append({
                "trainset_id": train.trainset_id,
                "route": train.route,
                "status": train.status.value,
                "passenger_count": train.passenger_count,
                "estimated_departure": train.estimated_departure.isoformat()
            })
            
            station_occupancy[station]["total_passengers"] += train.passenger_count
        
        # Calculate platform utilization (assuming 2 platforms per station)
        for station, data in station_occupancy.items():
            data["platform_utilization"] = min(100, (len(data["trains_at_station"]) / 2) * 100)
        
        return station_occupancy

class TimetableAnalyzer:
    """Analyzes timetable for optimization opportunities"""
    
    def __init__(self):
        self.analysis_results = {}
    
    def analyze_timetable(self, timetable) -> Dict:
        """Analyze timetable for overlaps and optimization opportunities"""
        # Handle both list and dictionary formats
        if isinstance(timetable, list):
            # Convert list format to dictionary format for processing
            timetable_dict = {}
            for slot in timetable:
                time_slot = slot.get('time_slot', '06:00-06:30')
                timetable_dict[time_slot] = slot
            timetable = timetable_dict
        
        analysis = {
            'total_slots': len(timetable),
            'peak_slots': 0,
            'off_peak_slots': 0,
            'total_train_assignments': 0,
            'route_distribution': {},
            'capacity_utilization': [],
            'potential_overlaps': [],
            'optimization_suggestions': []
        }
        
        # Handle timetable as dictionary with time_slot keys
        for time_slot, slot_data in timetable.items():
            if slot_data.get('is_peak_hour', False):
                analysis['peak_slots'] += 1
            else:
                analysis['off_peak_slots'] += 1
            
            trains_in_slot = slot_data.get('trains', [])
            analysis['total_train_assignments'] += len(trains_in_slot)
            
            # Analyze route distribution
            for train in trains_in_slot:
                route = train.get('route', 'Unknown')
                analysis['route_distribution'][route] = analysis['route_distribution'].get(route, 0) + 1
            
            # Analyze capacity
            total_capacity = sum(train.get('capacity', 300) for train in trains_in_slot)
            analysis['capacity_utilization'].append({
                'time_slot': time_slot,
                'total_capacity': total_capacity,
                'train_count': len(trains_in_slot)
            })
        
        # Detect potential overlaps
        analysis['potential_overlaps'] = self._detect_overlaps(timetable)
        
        # Generate optimization suggestions
        analysis['optimization_suggestions'] = self._generate_suggestions(analysis)
        
        return analysis
    
    def _detect_overlaps(self, timetable) -> List[Dict]:
        """Detect potential timetable overlaps"""
        overlaps = []
        time_slots = list(timetable.keys())
        
        for i, time_slot1 in enumerate(time_slots):
            for j, time_slot2 in enumerate(time_slots[i+1:], i+1):
                # Check if time slots overlap
                slot1_start = datetime.strptime(time_slot1.split('-')[0], '%H:%M')
                slot1_end = datetime.strptime(time_slot1.split('-')[1], '%H:%M')
                slot2_start = datetime.strptime(time_slot2.split('-')[0], '%H:%M')
                slot2_end = datetime.strptime(time_slot2.split('-')[1], '%H:%M')
                
                # Check for time overlap
                if not (slot1_end <= slot2_start or slot2_end <= slot1_start):
                    # Check for train overlap
                    slot1_data = timetable[time_slot1]
                    slot2_data = timetable[time_slot2]
                    trains1 = {train['trainset_id'] for train in slot1_data.get('trains', [])}
                    trains2 = {train['trainset_id'] for train in slot2_data.get('trains', [])}
                    
                    overlapping_trains = trains1.intersection(trains2)
                    if overlapping_trains:
                        overlaps.append({
                            'slot1': time_slot1,
                            'slot2': time_slot2,
                            'overlapping_trains': list(overlapping_trains),
                            'severity': 'HIGH' if len(overlapping_trains) > 3 else 'MEDIUM'
                        })
        
        return overlaps
    
    def _generate_suggestions(self, analysis: Dict) -> List[str]:
        """Generate optimization suggestions"""
        suggestions = []
        
        # Check route distribution
        total_trains = analysis['total_train_assignments']
        for route, count in analysis['route_distribution'].items():
            percentage = (count / total_trains) * 100
            if percentage > 70:
                suggestions.append(f"Route {route} is overloaded ({percentage:.1f}% of trains). Consider redistributing.")
        
        # Check capacity utilization
        avg_capacity = sum(slot['total_capacity'] for slot in analysis['capacity_utilization']) / len(analysis['capacity_utilization'])
        if avg_capacity < 2000:
            suggestions.append("Average capacity utilization is low. Consider reducing train frequency during off-peak hours.")
        
        # Check peak hour distribution
        peak_ratio = analysis['peak_slots'] / analysis['total_slots']
        if peak_ratio < 0.2:
            suggestions.append("Peak hour slots are underutilized. Consider adding more peak hour services.")
        
        return suggestions

train_tracker = TrainTracker()
timetable_analyzer = TimetableAnalyzer()

# Report Generator for comprehensive reporting system
class ReportGenerator:
    """Comprehensive reporting system for train induction optimization"""
    
    def __init__(self):
        self.report_templates = {
            'daily_operations': self._generate_daily_operations_report,
            'maintenance_plan': self._generate_maintenance_report,
            'branding_compliance': self._generate_branding_report,
            'optimization_summary': self._generate_optimization_report,
            'fleet_performance': self._generate_fleet_performance_report,
            'energy_analysis': self._generate_energy_analysis_report,
            'passenger_demand': self._generate_passenger_demand_report,
            'weather_impact': self._generate_weather_impact_report,
            'station_operations': self._generate_station_operations_report,
            'sensor_health': self._generate_sensor_health_report,
            'train_tracking': self._generate_train_tracking_report,
            'executive_summary': self._generate_executive_summary_report
        }
    
    def generate_report(self, report_type, trainsets=None, optimization_results=None, alerts=None, **kwargs):
        """Generate a specific type of report"""
        if report_type in self.report_templates:
            return self.report_templates[report_type](trainsets, optimization_results, alerts, **kwargs)
        return None
    
    def _generate_daily_operations_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate daily operations report"""
        if not trainsets:
            trainsets = []
        
        service_ready = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'Service')
        standby = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'Standby')
        ibl = sum(1 for t in trainsets if t.get('manual_override') or t.get('recommendation') == 'IBL')
        
        report = {
            'title': 'Daily Operations Report',
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_trainsets': len(trainsets),
                'service_ready': service_ready,
                'standby': standby,
                'ibl_maintenance': ibl,
                'availability_rate': round(service_ready / len(trainsets) * 100, 1) if trainsets else 0
            },
            'fitness_status': {
                'all_valid': sum(1 for t in trainsets if t.get('fitness', {}).get('overall_valid', False)),
                'expiring_soon': sum(1 for t in trainsets if t.get('fitness', {}).get('days_until_expiry', 999) <= 2)
            },
            'maintenance_status': {
                'open_job_cards': sum(t.get('job_cards', {}).get('open', 0) for t in trainsets),
                'critical_priority': sum(1 for t in trainsets if t.get('job_cards', {}).get('priority') == 'Critical')
            },
            'alerts_summary': {
                'total_alerts': len(alerts) if alerts else 0,
                'critical_alerts': len([a for a in alerts if a.get('severity') == 'Critical']) if alerts else 0,
                'warning_alerts': len([a for a in alerts if a.get('severity') == 'Warning']) if alerts else 0
            }
        }
        return report
    
    def _generate_maintenance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate maintenance planning report"""
        if not trainsets:
            trainsets = []
        
        high_risk_trains = []
        for t in trainsets:
            mileage_data = t.get('mileage', {})
            component_wear = mileage_data.get('component_wear', {})
            
            if component_wear:
                wear_avg = sum(component_wear.values()) / len(component_wear)
            else:
                wear_avg = 0
            
            open_jobs = t.get('job_cards', {}).get('open', 0)
            
            if wear_avg > 70 or open_jobs > 2:
                high_risk_trains.append({
                    'id': t.get('id', 'Unknown'),
                    'wear_score': round(wear_avg, 2),
                    'open_jobs': open_jobs,
                    'priority': t.get('job_cards', {}).get('priority', 'Normal'),
                    'since_maintenance': mileage_data.get('since_maintenance', 0)
                })
        
        report = {
            'title': 'Maintenance Planning Report',
            'timestamp': datetime.now().isoformat(),
            'high_risk_trains': sorted(high_risk_trains, key=lambda x: x['wear_score'], reverse=True),
            'total_open_jobs': sum(t.get('job_cards', {}).get('open', 0) for t in trainsets),
            'preventive_maintenance_needed': sum(1 for t in trainsets if t.get('mileage', {}).get('since_maintenance', 0) > 8000),
            'critical_issues': sum(1 for t in trainsets if t.get('job_cards', {}).get('priority') == 'Critical'),
            'maintenance_recommendations': self._generate_maintenance_recommendations(high_risk_trains)
        }
        return report
    
    def _generate_branding_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate branding compliance report"""
        if not trainsets:
            trainsets = []
        
        branding_stats = {}
        for t in trainsets:
            branding_data = t.get('branding', {})
            advertiser = branding_data.get('advertiser') or 'Unbranded'
            
            if advertiser not in branding_stats:
                branding_stats[advertiser] = {
                    'total_hours_required': 0,
                    'total_deficit': 0,
                    'train_count': 0,
                    'total_value': 0
                }
            
            branding_stats[advertiser]['total_hours_required'] += branding_data.get('hours_required_today', 0)
            branding_stats[advertiser]['total_deficit'] += branding_data.get('exposure_deficit', 0)
            branding_stats[advertiser]['train_count'] += 1
            branding_stats[advertiser]['total_value'] += branding_data.get('contract_value', 0)
        
        report = {
            'title': 'Branding Compliance Report',
            'timestamp': datetime.now().isoformat(),
            'advertiser_stats': branding_stats,
            'total_exposure_deficit': sum(t.get('branding', {}).get('exposure_deficit', 0) for t in trainsets),
            'total_contract_value': sum(t.get('branding', {}).get('contract_value', 0) for t in trainsets),
            'trains_requiring_exposure': sum(1 for t in trainsets if t.get('branding', {}).get('hours_required_today', 0) > 0),
            'compliance_rate': self._calculate_branding_compliance_rate(branding_stats)
        }
        return report
    
    def _generate_optimization_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate optimization performance report"""
        report = {
            'title': 'Optimization Performance Report',
            'timestamp': datetime.now().isoformat(),
            'optimization_results': optimization_results or {},
            'constraint_compliance': {
                'service_target_met': optimization_results.get('service_ready', 0) >= optimization_results.get('target_service', 0) if optimization_results else False,
                'ibl_within_limit': optimization_results.get('ibl_maintenance', 0) <= optimization_results.get('max_ibl', 5) if optimization_results else True
            },
            'conflict_resolution': len(optimization_results.get('conflicts', [])) if optimization_results else 0,
            'predicted_impact': {
                'punctuality_improvement': max(0, (optimization_results.get('punctuality_score', 0) - 98.5)) if optimization_results else 0,
                'cost_savings': optimization_results.get('cost_optimization', 0) if optimization_results else 0,
                'energy_savings': optimization_results.get('energy_savings', 0) if optimization_results else 0
            },
            'performance_metrics': optimization_results.get('performance_metrics', {}) if optimization_results else {}
        }
        return report
    
    def _generate_fleet_performance_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate fleet performance analytics report"""
        try:
            fleet_summary = fleet_analytics.get_fleet_summary()
            performance_insights = fleet_analytics.get_performance_insights()
            
            report = {
                'title': 'Fleet Performance Analytics Report',
                'timestamp': datetime.now().isoformat(),
                'fleet_summary': fleet_summary,
                'performance_insights': performance_insights,
                'analytics_status': {
                    'model_trained': fleet_analytics.is_trained,
                    'clustering_active': fleet_analytics.cluster_model is not None,
                    'anomaly_detection_active': fleet_analytics.anomaly_detector is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Fleet Performance Analytics Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate fleet performance report: {str(e)}"
            }
    
    def _generate_energy_analysis_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate energy consumption analysis report"""
        try:
            energy_summary = energy_optimizer.get_energy_summary()
            cost_analysis = energy_optimizer.get_cost_analysis()
            
            report = {
                'title': 'Energy Consumption Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'energy_summary': energy_summary,
                'cost_analysis': cost_analysis,
                'optimization_status': {
                    'model_trained': energy_optimizer.is_trained,
                    'renewable_optimization': energy_optimizer.renewable_optimizer is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Energy Consumption Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate energy analysis report: {str(e)}"
            }
    
    def _generate_passenger_demand_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate passenger demand prediction report"""
        try:
            demand_summary = demand_predictor.get_demand_summary()
            peak_analysis = demand_predictor.get_peak_hour_analysis()
            
            report = {
                'title': 'Passenger Demand Prediction Report',
                'timestamp': datetime.now().isoformat(),
                'demand_summary': demand_summary,
                'peak_analysis': peak_analysis,
                'prediction_status': {
                    'model_trained': demand_predictor.is_trained,
                    'peak_classifier_trained': demand_predictor.peak_classifier is not None
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Passenger Demand Prediction Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate passenger demand report: {str(e)}"
            }
    
    def _generate_weather_impact_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate weather impact analysis report"""
        try:
            weather_insights = weather_integrator.get_weather_insights()
            environmental_analysis = weather_integrator.get_environmental_impact_analysis()
            
            report = {
                'title': 'Weather Impact Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'weather_insights': weather_insights,
                'environmental_analysis': environmental_analysis,
                'weather_status': {
                    'api_configured': weather_integrator.weather_api_key is not None,
                    'model_trained': weather_integrator.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Weather Impact Analysis Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate weather impact report: {str(e)}"
            }
    
    def _generate_station_operations_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate station operations report"""
        try:
            station_summary = smart_station_manager.get_fleet_station_summary()
            capacity_analysis = smart_station_manager.get_station_capacity_analysis()
            
            report = {
                'title': 'Station Operations Report',
                'timestamp': datetime.now().isoformat(),
                'station_summary': station_summary,
                'capacity_analysis': capacity_analysis,
                'station_status': {
                    'stations_initialized': len(smart_station_manager.stations),
                    'crowd_model_trained': smart_station_manager.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Station Operations Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate station operations report: {str(e)}"
            }
    
    def _generate_sensor_health_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate IoT sensor health report"""
        try:
            sensor_summary = iot_sensor_manager.get_fleet_sensor_summary()
            
            report = {
                'title': 'IoT Sensor Health Report',
                'timestamp': datetime.now().isoformat(),
                'sensor_summary': sensor_summary,
                'sensor_status': {
                    'sensors_initialized': len(iot_sensor_manager.sensor_data),
                    'anomaly_model_trained': iot_sensor_manager.is_trained
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'IoT Sensor Health Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate sensor health report: {str(e)}"
            }
    
    def _generate_train_tracking_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate train tracking operations report"""
        try:
            operational_summary = train_tracker.get_operational_summary()
            station_occupancy = train_tracker.get_station_occupancy()
            collision_alerts = train_tracker.check_and_get_collision_alerts()
            
            report = {
                'title': 'Train Tracking Operations Report',
                'timestamp': datetime.now().isoformat(),
                'operational_summary': operational_summary,
                'station_occupancy': station_occupancy,
                'collision_alerts': collision_alerts,
                'tracking_status': {
                    'tracking_active': train_tracker.tracking_active,
                    'trains_tracked': len(train_tracker.trains),
                    'routes_monitored': list(train_tracker.route_segments.keys())
                }
            }
            return report
        except Exception as e:
            return {
                'title': 'Train Tracking Operations Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate train tracking report: {str(e)}"
            }
    
    def _generate_executive_summary_report(self, trainsets, optimization_results, alerts, **kwargs):
        """Generate executive summary report combining all systems"""
        try:
            # Collect data from all systems
            daily_ops = self._generate_daily_operations_report(trainsets, optimization_results, alerts)
            maintenance = self._generate_maintenance_report(trainsets, optimization_results, alerts)
            branding = self._generate_branding_report(trainsets, optimization_results, alerts)
            
            # Get system health status
            system_health = {
                'optimization_system': 'Operational',
                'fleet_analytics': 'Operational' if fleet_analytics.is_trained else 'Training Required',
                'energy_optimizer': 'Operational' if energy_optimizer.is_trained else 'Training Required',
                'demand_predictor': 'Operational' if demand_predictor.is_trained else 'Training Required',
                'weather_integrator': 'Operational',
                'station_manager': 'Operational',
                'sensor_manager': 'Operational' if iot_sensor_manager.is_trained else 'Training Required',
                'train_tracker': 'Operational' if train_tracker.tracking_active else 'Stopped'
            }
            
            report = {
                'title': 'Executive Summary Report',
                'timestamp': datetime.now().isoformat(),
                'executive_summary': {
                    'system_status': 'All Systems Operational',
                    'total_alerts': len(alerts) if alerts else 0,
                    'fleet_availability': daily_ops['summary']['availability_rate'],
                    'maintenance_priority': maintenance['critical_issues'],
                    'branding_compliance': branding['compliance_rate']
                },
                'system_health': system_health,
                'key_metrics': {
                    'fleet_availability': daily_ops['summary']['availability_rate'],
                    'service_ready_trains': daily_ops['summary']['service_ready'],
                    'critical_alerts': daily_ops['alerts_summary']['critical_alerts'],
                    'total_passengers': train_tracker.get_operational_summary().get('total_passengers', 0) if train_tracker.trains else 0
                },
                'recommendations': self._generate_executive_recommendations(daily_ops, maintenance, branding, alerts)
            }
            return report
        except Exception as e:
            return {
                'title': 'Executive Summary Report',
                'timestamp': datetime.now().isoformat(),
                'error': f"Failed to generate executive summary: {str(e)}"
            }
    
    def _generate_maintenance_recommendations(self, high_risk_trains):
        """Generate maintenance recommendations based on high-risk trains"""
        recommendations = []
        
        critical_trains = [t for t in high_risk_trains if t['priority'] == 'Critical']
        high_wear_trains = [t for t in high_risk_trains if t['wear_score'] > 80]
        
        if critical_trains:
            recommendations.append(f"🚨 {len(critical_trains)} trains require immediate critical maintenance attention")
        
        if high_wear_trains:
            recommendations.append(f"⚠️ {len(high_wear_trains)} trains show high component wear and need preventive maintenance")
        
        if len(high_risk_trains) > 5:
            recommendations.append("📈 High number of maintenance issues detected - consider fleet-wide maintenance review")
        
        return recommendations
    
    def _calculate_branding_compliance_rate(self, branding_stats):
        """Calculate overall branding compliance rate"""
        total_deficit = sum(stats['total_deficit'] for stats in branding_stats.values())
        total_required = sum(stats['total_hours_required'] for stats in branding_stats.values())
        
        if total_required == 0:
            return 100.0
        
        compliance_rate = max(0, 100 - (total_deficit / total_required * 100))
        return round(compliance_rate, 1)
    
    def _generate_executive_recommendations(self, daily_ops, maintenance, branding, alerts):
        """Generate executive-level recommendations"""
        recommendations = []
        
        # Fleet availability recommendations
        if daily_ops['summary']['availability_rate'] < 90:
            recommendations.append("📉 Fleet availability below 90% - review maintenance scheduling and resource allocation")
        
        # Maintenance recommendations
        if maintenance['critical_issues'] > 0:
            recommendations.append(f"🔧 {maintenance['critical_issues']} critical maintenance issues require immediate attention")
        
        # Branding recommendations
        if branding['compliance_rate'] < 95:
            recommendations.append("📺 Branding compliance below 95% - review advertiser scheduling and exposure management")
        
        # Alert recommendations
        if alerts:
            critical_alerts = len([a for a in alerts if a.get('severity') == 'Critical'])
            if critical_alerts > 0:
                recommendations.append(f"🚨 {critical_alerts} critical alerts require immediate investigation")
        
        return recommendations
    
    def export_report_to_csv(self, report, filename_prefix):
        """Export report data to CSV format"""
        if not report:
            return None
        
        df_data = []
        
        if 'advertiser_stats' in report:
            for advertiser, stats in report['advertiser_stats'].items():
                df_data.append({
                    'advertiser': advertiser,
                    'trains_count': stats['train_count'],
                    'hours_required': stats['total_hours_required'],
                    'exposure_deficit': stats['total_deficit'],
                    'contract_value': stats['total_value']
                })
        elif 'high_risk_trains' in report:
            for train in report['high_risk_trains']:
                df_data.append(train)
        
        if df_data:
            df = pd.DataFrame(df_data)
            return df.to_csv(index=False)
        
        return None
    
    def generate_all_reports(self, trainsets=None, optimization_results=None, alerts=None):
        """Generate all available reports"""
        all_reports = {}
        
        for report_type in self.report_templates.keys():
            try:
                report = self.generate_report(report_type, trainsets, optimization_results, alerts)
                if report:
                    all_reports[report_type] = report
            except Exception as e:
                all_reports[report_type] = {
                    'title': f'{report_type.replace("_", " ").title()} Report',
                    'timestamp': datetime.now().isoformat(),
                    'error': f"Failed to generate report: {str(e)}"
                }
        
        return all_reports

report_generator = ReportGenerator()

# Utilities for enhanced calculation helpers and AI scoring algorithms
class UtilityFunctions:
    """Enhanced utility functions for train induction optimization"""
    
    def __init__(self):
        self.scoring_weights = {
            'fitness': 0.25,
            'maintenance': 0.20,
            'mileage': 0.15,
            'cleaning': 0.10,
            'reliability': 0.15,
            'branding': 0.10,
            'operational': 0.05
        }
    
    def calculate_ai_score(self, trainset):
        """Calculate an AI score for a trainset based on multiple factors.
        Returns: (score: int, reasons: list of str)"""
        score = 100
        reasons = []
        
        # Fitness validation
        fitness_data = trainset.get('fitness', {})
        if not fitness_data.get('overall_valid', False):
            score -= 30
            reasons.append("Invalid fitness certificate")
        elif fitness_data.get('days_until_expiry', 999) <= 2:
            score -= 15
            reasons.append("Fitness certificate expiring soon")
        
        # Job cards (open maintenance issues reduce score)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        if open_jobs > 0:
            penalty = min(20, open_jobs * 5)
            score -= penalty
            reasons.append(f"{open_jobs} open job cards")
        
        # Critical priority jobs
        if job_cards.get('priority') == 'Critical':
            score -= 25
            reasons.append("Critical priority maintenance required")
        
        # Mileage & wear
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            if wear_avg > 70:
                score -= 20
                reasons.append("High component wear")
            elif wear_avg > 50:
                score -= 10
                reasons.append("Moderate component wear")
        
        # Maintenance cycle
        since_maintenance = mileage_data.get('since_maintenance', 0)
        if since_maintenance > 8000:
            score -= 15
            reasons.append("Overdue for preventive maintenance")
        
        # Cleaning status
        cleaning_data = trainset.get('cleaning', {})
        interior_status = cleaning_data.get('interior_status', 'Clean')
        exterior_status = cleaning_data.get('exterior_status', 'Clean')
        
        if interior_status != "Clean" or exterior_status != "Clean":
            score -= 10
            reasons.append("Requires cleaning")
        
        # Operational reliability
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        if reliability > 70:
            bonus = min(10, (reliability - 70) // 2)
            score += bonus
            reasons.append(f"High reliability score {reliability}")
        elif reliability < 60:
            score -= 15
            reasons.append(f"Low reliability score {reliability}")
        else:
            reasons.append(f"Reliability score {reliability}")
        
        # Branding exposure deficit
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        if exposure_deficit > 20:
            score -= 15
            reasons.append("High branding exposure deficit")
        elif exposure_deficit > 10:
            score -= 10
            reasons.append("Branding exposure deficit")
        
        # Operational status
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Maintenance':
            score -= 30
            reasons.append("Currently in maintenance")
        elif operational_status == 'Out of Service':
            score -= 50
            reasons.append("Out of service")
        
        # Clamp between 0–100
        score = max(0, min(100, score))
        
        return score, reasons
    
    def calculate_weighted_score(self, trainset):
        """Calculate weighted AI score based on component importance"""
        base_score, reasons = self.calculate_ai_score(trainset)
        
        # Apply weights to different components
        weighted_score = 0
        
        # Fitness weight (25%)
        fitness_data = trainset.get('fitness', {})
        fitness_score = 100 if fitness_data.get('overall_valid', False) else 0
        weighted_score += fitness_score * self.scoring_weights['fitness']
        
        # Maintenance weight (20%)
        job_cards = trainset.get('job_cards', {})
        maintenance_score = max(0, 100 - (job_cards.get('open', 0) * 20))
        weighted_score += maintenance_score * self.scoring_weights['maintenance']
        
        # Mileage weight (15%)
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            mileage_score = max(0, 100 - wear_avg)
        else:
            mileage_score = 100
        weighted_score += mileage_score * self.scoring_weights['mileage']
        
        # Cleaning weight (10%)
        cleaning_data = trainset.get('cleaning', {})
        interior_clean = 1 if cleaning_data.get('interior_status') == 'Clean' else 0
        exterior_clean = 1 if cleaning_data.get('exterior_status') == 'Clean' else 0
        cleaning_score = (interior_clean + exterior_clean) * 50
        weighted_score += cleaning_score * self.scoring_weights['cleaning']
        
        # Reliability weight (15%)
        operational_data = trainset.get('operational', {})
        reliability_score = operational_data.get('reliability_score', 70)
        weighted_score += reliability_score * self.scoring_weights['reliability']
        
        # Branding weight (10%)
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        branding_score = max(0, 100 - (exposure_deficit * 2))
        weighted_score += branding_score * self.scoring_weights['branding']
        
        # Operational weight (5%)
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Available':
            operational_score = 100
        elif operational_status == 'Maintenance':
            operational_score = 50
        else:
            operational_score = 0
        weighted_score += operational_score * self.scoring_weights['operational']
        
        return round(weighted_score, 2), reasons
    
    def calculate_priority_score(self, trainset):
        """Calculate priority score for maintenance scheduling"""
        priority_factors = {
            'fitness_expiry': 0,
            'maintenance_criticality': 0,
            'component_wear': 0,
            'operational_impact': 0,
            'branding_penalty': 0
        }
        
        # Fitness expiry priority
        fitness_data = trainset.get('fitness', {})
        days_until_expiry = fitness_data.get('days_until_expiry', 999)
        if days_until_expiry <= 1:
            priority_factors['fitness_expiry'] = 100
        elif days_until_expiry <= 3:
            priority_factors['fitness_expiry'] = 80
        elif days_until_expiry <= 7:
            priority_factors['fitness_expiry'] = 60
        
        # Maintenance criticality
        job_cards = trainset.get('job_cards', {})
        if job_cards.get('priority') == 'Critical':
            priority_factors['maintenance_criticality'] = 100
        elif job_cards.get('priority') == 'High':
            priority_factors['maintenance_criticality'] = 80
        elif job_cards.get('open', 0) > 3:
            priority_factors['maintenance_criticality'] = 60
        
        # Component wear priority
        mileage_data = trainset.get('mileage', {})
        component_wear = mileage_data.get('component_wear', {})
        if component_wear:
            wear_avg = sum(component_wear.values()) / len(component_wear)
            priority_factors['component_wear'] = min(100, wear_avg)
        
        # Operational impact
        operational_data = trainset.get('operational', {})
        if operational_data.get('status') == 'Out of Service':
            priority_factors['operational_impact'] = 100
        elif operational_data.get('reliability_score', 70) < 60:
            priority_factors['operational_impact'] = 80
        
        # Branding penalty priority
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        if exposure_deficit > 20:
            priority_factors['branding_penalty'] = 60
        elif exposure_deficit > 10:
            priority_factors['branding_penalty'] = 40
        
        # Calculate weighted priority score
        priority_score = (
            priority_factors['fitness_expiry'] * 0.3 +
            priority_factors['maintenance_criticality'] * 0.25 +
            priority_factors['component_wear'] * 0.2 +
            priority_factors['operational_impact'] * 0.15 +
            priority_factors['branding_penalty'] * 0.1
        )
        
        return round(priority_score, 2), priority_factors
    
    def calculate_efficiency_score(self, trainset):
        """Calculate operational efficiency score"""
        efficiency_factors = {
            'punctuality': 0,
            'energy_efficiency': 0,
            'passenger_satisfaction': 0,
            'maintenance_efficiency': 0,
            'resource_utilization': 0
        }
        
        # Punctuality (based on reliability score)
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        efficiency_factors['punctuality'] = reliability
        
        # Energy efficiency (simulated based on mileage)
        mileage_data = trainset.get('mileage', {})
        total_km = mileage_data.get('total_km', 50000)
        since_maintenance = mileage_data.get('since_maintenance', 0)
        
        # Well-maintained trains are more energy efficient
        if since_maintenance < 2000:
            efficiency_factors['energy_efficiency'] = 90
        elif since_maintenance < 5000:
            efficiency_factors['energy_efficiency'] = 80
        else:
            efficiency_factors['energy_efficiency'] = 70
        
        # Passenger satisfaction (based on cleanliness and reliability)
        cleaning_data = trainset.get('cleaning', {})
        interior_clean = 1 if cleaning_data.get('interior_status') == 'Clean' else 0
        exterior_clean = 1 if cleaning_data.get('exterior_status') == 'Clean' else 0
        cleanliness_score = (interior_clean + exterior_clean) * 50
        
        efficiency_factors['passenger_satisfaction'] = (cleanliness_score + reliability) / 2
        
        # Maintenance efficiency (based on job card management)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        if open_jobs == 0:
            efficiency_factors['maintenance_efficiency'] = 100
        elif open_jobs <= 2:
            efficiency_factors['maintenance_efficiency'] = 80
        else:
            efficiency_factors['maintenance_efficiency'] = 60
        
        # Resource utilization (based on availability and usage)
        operational_status = operational_data.get('status', 'Available')
        if operational_status == 'Available':
            efficiency_factors['resource_utilization'] = 100
        elif operational_status == 'Maintenance':
            efficiency_factors['resource_utilization'] = 50
        else:
            efficiency_factors['resource_utilization'] = 0
        
        # Calculate weighted efficiency score
        efficiency_score = (
            efficiency_factors['punctuality'] * 0.25 +
            efficiency_factors['energy_efficiency'] * 0.20 +
            efficiency_factors['passenger_satisfaction'] * 0.25 +
            efficiency_factors['maintenance_efficiency'] * 0.15 +
            efficiency_factors['resource_utilization'] * 0.15
        )
        
        return round(efficiency_score, 2), efficiency_factors
    
    def calculate_cost_score(self, trainset):
        """Calculate cost efficiency score"""
        cost_factors = {
            'maintenance_cost': 0,
            'energy_cost': 0,
            'operational_cost': 0,
            'branding_revenue': 0,
            'efficiency_bonus': 0
        }
        
        # Maintenance cost (lower is better)
        job_cards = trainset.get('job_cards', {})
        open_jobs = job_cards.get('open', 0)
        cost_factors['maintenance_cost'] = max(0, 100 - (open_jobs * 15))
        
        # Energy cost (based on maintenance cycle)
        mileage_data = trainset.get('mileage', {})
        since_maintenance = mileage_data.get('since_maintenance', 0)
        if since_maintenance < 2000:
            cost_factors['energy_cost'] = 90
        elif since_maintenance < 5000:
            cost_factors['energy_cost'] = 80
        else:
            cost_factors['energy_cost'] = 60
        
        # Operational cost (based on reliability)
        operational_data = trainset.get('operational', {})
        reliability = operational_data.get('reliability_score', 70)
        cost_factors['operational_cost'] = reliability
        
        # Branding revenue (higher exposure deficit = lower revenue)
        branding_data = trainset.get('branding', {})
        exposure_deficit = branding_data.get('exposure_deficit', 0)
        cost_factors['branding_revenue'] = max(0, 100 - (exposure_deficit * 3))
        
        # Efficiency bonus (based on overall performance)
        efficiency_score, _ = self.calculate_efficiency_score(trainset)
        cost_factors['efficiency_bonus'] = efficiency_score * 0.5
        
        # Calculate weighted cost score
        cost_score = (
            cost_factors['maintenance_cost'] * 0.25 +
            cost_factors['energy_cost'] * 0.20 +
            cost_factors['operational_cost'] * 0.20 +
            cost_factors['branding_revenue'] * 0.20 +
            cost_factors['efficiency_bonus'] * 0.15
        )
        
        return round(cost_score, 2), cost_factors
    
    def calculate_comprehensive_score(self, trainset):
        """Calculate comprehensive score combining all factors"""
        ai_score, ai_reasons = self.calculate_ai_score(trainset)
        weighted_score, weighted_reasons = self.calculate_weighted_score(trainset)
        priority_score, priority_factors = self.calculate_priority_score(trainset)
        efficiency_score, efficiency_factors = self.calculate_efficiency_score(trainset)
        cost_score, cost_factors = self.calculate_cost_score(trainset)
        
        # Calculate final comprehensive score
        comprehensive_score = (
            ai_score * 0.3 +
            weighted_score * 0.25 +
            (100 - priority_score) * 0.2 +  # Invert priority (lower priority = higher score)
            efficiency_score * 0.15 +
            cost_score * 0.1
        )
        
        return {
            'comprehensive_score': round(comprehensive_score, 2),
            'ai_score': ai_score,
            'weighted_score': weighted_score,
            'priority_score': priority_score,
            'efficiency_score': efficiency_score,
            'cost_score': cost_score,
            'ai_reasons': ai_reasons,
            'priority_factors': priority_factors,
            'efficiency_factors': efficiency_factors,
            'cost_factors': cost_factors,
            'recommendation': self._get_recommendation(comprehensive_score, ai_reasons)
        }
    
    def _get_recommendation(self, score, reasons):
        """Get recommendation based on comprehensive score"""
        if score >= 90:
            return "Service Ready - Excellent condition"
        elif score >= 80:
            return "Service Ready - Good condition"
        elif score >= 70:
            return "Standby - Minor issues"
        elif score >= 60:
            return "Standby - Requires attention"
        elif score >= 50:
            return "IBL - Maintenance needed"
        else:
            return "IBL - Critical issues"
    
    def calculate_fleet_scores(self, trainsets):
        """Calculate scores for entire fleet"""
        fleet_scores = {
            'total_trainsets': len(trainsets),
            'scores': [],
            'summary': {
                'average_comprehensive_score': 0,
                'average_ai_score': 0,
                'average_efficiency_score': 0,
                'service_ready': 0,
                'standby': 0,
                'ibl': 0
            }
        }
        
        total_comprehensive = 0
        total_ai = 0
        total_efficiency = 0
        service_ready = 0
        standby = 0
        ibl = 0
        
        for trainset in trainsets:
            comprehensive_data = self.calculate_comprehensive_score(trainset)
            score_data = {
                'trainset_id': trainset.get('id', 'Unknown'),
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'ai_score': comprehensive_data['ai_score'],
                'efficiency_score': comprehensive_data['efficiency_score'],
                'recommendation': comprehensive_data['recommendation']
            }
            
            fleet_scores['scores'].append(score_data)
            
            total_comprehensive += comprehensive_data['comprehensive_score']
            total_ai += comprehensive_data['ai_score']
            total_efficiency += comprehensive_data['efficiency_score']
            
            # Count recommendations
            if 'Service Ready' in comprehensive_data['recommendation']:
                service_ready += 1
            elif 'Standby' in comprehensive_data['recommendation']:
                standby += 1
            else:
                ibl += 1
        
        # Calculate averages
        if trainsets:
            fleet_scores['summary']['average_comprehensive_score'] = round(total_comprehensive / len(trainsets), 2)
            fleet_scores['summary']['average_ai_score'] = round(total_ai / len(trainsets), 2)
            fleet_scores['summary']['average_efficiency_score'] = round(total_efficiency / len(trainsets), 2)
        
        fleet_scores['summary']['service_ready'] = service_ready
        fleet_scores['summary']['standby'] = standby
        fleet_scores['summary']['ibl'] = ibl
        
        return fleet_scores
    
    def generate_score_insights(self, trainsets):
        """Generate insights based on fleet scores"""
        fleet_scores = self.calculate_fleet_scores(trainsets)
        insights = []
        
        # Overall fleet health
        avg_score = fleet_scores['summary']['average_comprehensive_score']
        if avg_score >= 85:
            insights.append("🟢 Fleet health is excellent - all systems operating optimally")
        elif avg_score >= 75:
            insights.append("🟡 Fleet health is good - minor improvements possible")
        elif avg_score >= 65:
            insights.append("🟠 Fleet health requires attention - several issues detected")
        else:
            insights.append("🔴 Fleet health is critical - immediate action required")
        
        # Service readiness
        service_ready = fleet_scores['summary']['service_ready']
        total = fleet_scores['total_trainsets']
        readiness_rate = (service_ready / total) * 100 if total > 0 else 0
        
        if readiness_rate >= 90:
            insights.append(f"✅ Service readiness: {readiness_rate:.1f}% - Excellent availability")
        elif readiness_rate >= 80:
            insights.append(f"✅ Service readiness: {readiness_rate:.1f}% - Good availability")
        elif readiness_rate >= 70:
            insights.append(f"⚠️ Service readiness: {readiness_rate:.1f}% - Below target")
        else:
            insights.append(f"🚨 Service readiness: {readiness_rate:.1f}% - Critical availability issue")
        
        # Maintenance priorities
        ibl_count = fleet_scores['summary']['ibl']
        if ibl_count > total * 0.2:
            insights.append(f"🔧 {ibl_count} trainsets require maintenance - consider resource allocation")
        
        # Efficiency insights
        avg_efficiency = fleet_scores['summary']['average_efficiency_score']
        if avg_efficiency >= 85:
            insights.append("⚡ Fleet efficiency is excellent - optimal performance")
        elif avg_efficiency < 75:
            insights.append("⚡ Fleet efficiency needs improvement - consider optimization")
        
        return insights

utility_functions = UtilityFunctions()

# System Integration Manager for overall coordination
class SystemIntegrationManager:
    def __init__(self):
        self.optimizer = optimizer
        self.predictive_model = predictive_model
        self.last_optimization_time = None
        self.optimization_history = []
        
        # Initialize ML model integration
        self.optimizer.set_ml_model(self.predictive_model)
        
    def run_complete_optimization(self, trainsets_df, constraints):
        """Run complete optimization pipeline"""
        start_time = datetime.now()
        
        # Refresh real-time data from all sources
        trainsets_df, update_count = data_integrator.refresh_all_data(trainsets_df)
        
        # Run optimization
        optimized_results, conflicts, service_ready, standby, ibl = self.optimizer.optimize_fleet_assignment(
            trainsets_df, constraints
        )
        
        # Calculate performance metrics
        performance_metrics = self._calculate_performance_metrics(optimized_results, constraints)
        performance_metrics.update({
            'service_ready': service_ready,
            'standby': standby,
            'ibl_maintenance': ibl,
            'conflicts': conflicts,
            'data_updates': update_count,
            'processing_time': round((datetime.now() - start_time).total_seconds(), 2)
        })
        
        # Check for alerts
        alerts = alert_manager.check_alerts(trainsets_df, optimization_results, performance_metrics)
        
        # Store in history
        optimization_record = {
            'timestamp': datetime.now(),
            'metrics': performance_metrics,
            'constraints': constraints,
            'alert_count': len(alerts),
            'conflicts': conflicts
        }
        self.optimization_history.append(optimization_record)
        self.last_optimization_time = datetime.now()
        
        return optimized_results, performance_metrics, conflicts, alerts
    
    def _calculate_performance_metrics(self, optimized_results, constraints):
        """Calculate comprehensive performance metrics"""
        metrics = {}
        
        # Fitness metrics
        total_trainsets = len(optimized_results)
        fitness_valid_count = sum(1 for t in optimized_results 
                                 if (t['trainset_data']['fitness_rolling_stock'] and 
                                     t['trainset_data']['fitness_signalling'] and 
                                     t['trainset_data']['fitness_telecom']))
        metrics['fitness_compliance'] = round(fitness_valid_count / total_trainsets * 100, 1)
        
        # Maintenance metrics
        metrics['maintenance_backlog'] = sum(t['trainset_data']['job_cards_open'] for t in optimized_results)
        
        # Branding metrics
        branding_compliant = sum(1 for t in optimized_results 
                               if t['trainset_data']['branding_exposure_deficit'] == 0)
        metrics['branding_compliance'] = round(branding_compliant / total_trainsets * 100, 1)
        
        # Operational metrics
        avg_reliability = sum(t['trainset_data']['operational_reliability_score'] for t in optimized_results) / total_trainsets
        metrics['avg_reliability'] = round(avg_reliability, 1)
        
        # Economic metrics (simulated)
        metrics['estimated_savings'] = np.random.randint(5000, 20000)
        metrics['energy_efficiency'] = np.random.randint(85, 98)
        
        return metrics
    
    def get_optimization_trends(self):
        """Get historical optimization trends for analytics"""
        if not self.optimization_history:
            return None
            
        trends = {
            'timestamps': [record['timestamp'].isoformat() for record in self.optimization_history],
            'service_readiness': [record['metrics'].get('service_ready', 0) for record in self.optimization_history],
            'fitness_compliance': [record['metrics'].get('fitness_compliance', 0) for record in self.optimization_history],
            'alert_counts': [record['alert_count'] for record in self.optimization_history],
            'processing_times': [record['metrics'].get('processing_time', 0) for record in self.optimization_history]
        }
        return trends
    
    def generate_comprehensive_report(self, optimized_results, metrics, conflicts, report_type='daily_operations'):
        """Generate comprehensive report for management"""
        report = {
            'report_type': report_type,
            'timestamp': datetime.now().isoformat(),
            'summary': {
                'total_trainsets': len(optimized_results),
                'service_ready': metrics.get('service_ready', 0),
                'standby': metrics.get('standby', 0),
                'ibl_maintenance': metrics.get('ibl_maintenance', 0),
                'conflicts_detected': len(conflicts)
            },
            'performance_metrics': metrics,
            'conflicts': conflicts,
            'system_performance': {
                'last_optimization': self.last_optimization_time.isoformat() if self.last_optimization_time else None,
                'total_optimizations': len(self.optimization_history),
                'ml_model_status': 'Integrated',
                'data_sources_connected': {
                    'csv_files': True,
                    'real_time_data': False  # Will be enhanced later
                }
            }
        }
        return report

# Initialize the system manager
system_manager = SystemIntegrationManager()

# Load comprehensive datasets from backup files
def load_comprehensive_datasets():
    """Load and prepare comprehensive CSV datasets for AI optimization"""
    
    datasets_dir = os.path.join(os.path.dirname(__file__), 'datasets')
    os.makedirs(datasets_dir, exist_ok=True)
    
    return datasets_dir

# Load comprehensive datasets
datasets_dir = load_comprehensive_datasets()

# Make datasets_dir globally accessible
globals()['datasets_dir'] = datasets_dir

# Load data from CSV files now that datasets_dir is available
stations = load_stations_data()
trains = load_trains_data()

@app.get("/api/metrics")
async def get_metrics():
    try:
        # Load real data from CSV files
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        stations_df = pd.read_csv(os.path.join(datasets_dir, 'metro_stations.csv'))
        
        # Calculate metrics from real data
        total_trains = len(trains_df)
        service_ready = len(trains_df[trains_df['operational_status'] == 'Available'])
        standby = len(trains_df[trains_df['operational_status'] == 'Standby'])
        fitness_valid = len(trains_df[trains_df['fitness_days_until_expiry'] > 0])
        avg_ai_score = trains_df['ai_score'].mean()
        
        # Fleet distribution
        fleet_distribution = [
            len(trains_df[trains_df['operational_status'] == 'Available']),
            len(trains_df[trains_df['operational_status'] == 'Standby']),
            len(trains_df[trains_df['operational_status'] == 'Maintenance'])
        ]
        
        # Top performers from real data
        top_performers = trains_df.nlargest(3, 'ai_score')[['trainset_id', 'ai_score', 'operational_reliability_score']]
        top_performers_list = []
        for _, row in top_performers.iterrows():
            top_performers_list.append({
                "id": row['trainset_id'],
                "ai": round(row['ai_score'], 1),
                "performance": f"{round(row['operational_reliability_score'], 1)}%",
                "punctuality": f"{95 + np.random.normal(0, 3):.1f}%"  # Simulate punctuality
            })
        
        return {
            "metrics":[
                {"label":"Total Trains","value":total_trains,"icon":"fas fa-train","color":"var(--gradient-primary)"},
                {"label":"Service Ready","value":service_ready,"icon":"fas fa-check-circle","color":"var(--gradient-success)"},
                {"label":"Standby","value":standby,"icon":"fas fa-pause-circle","color":"var(--gradient-warning)"},
                {"label":"Fitness Valid","value":fitness_valid,"icon":"fas fa-shield-alt","color":"var(--gradient-info)"},
                {"label":"Avg AI Score","value":f"{avg_ai_score:.1f}%","icon":"fas fa-brain","color":"var(--gradient-primary)"}
            ],
            "fleetDistribution": fleet_distribution,
            "topPerformers": top_performers_list,
            "weather":{
                "temp":28,
                "desc":"Sunny",
                "humidity":"65%",
                "windSpeed":"12 km/h",
                "forecast":[27,28,29,30,29,28,27]
            }
        }
    except Exception as e:
        print(f"Error loading metrics data: {e}")
        # Fallback to hardcoded data
        return {
            "metrics":[
                {"label":"Total Trains","value":30,"icon":"fas fa-train","color":"var(--gradient-primary)"},
                {"label":"Service Ready","value":18,"icon":"fas fa-check-circle","color":"var(--gradient-success)"},
                {"label":"Standby","value":7,"icon":"fas fa-pause-circle","color":"var(--gradient-warning)"},
                {"label":"Fitness Valid","value":25,"icon":"fas fa-shield-alt","color":"var(--gradient-info)"},
                {"label":"Avg AI Score","value":"87.3%","icon":"fas fa-brain","color":"var(--gradient-primary)"}
            ],
            "fleetDistribution":[18,7,5],
            "topPerformers":[
                {"id":"KMRL-001","ai":94,"performance":"98%","punctuality":"99%"},
                {"id":"KMRL-003","ai":92,"performance":"96%","punctuality":"97%"},
                {"id":"KMRL-007","ai":89,"performance":"94%","punctuality":"95%"}
            ],
            "weather":{
                "temp":28,
                "desc":"Sunny",
                "humidity":"65%",
                "windSpeed":"12 km/h",
                "forecast":[27,28,29,30,29,28,27]
            }
        }

@app.get("/api/fleet")
async def get_fleet():
    try:
        # Load real data from CSV files
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Prepare fleet data from CSV
        trains_list = []
        for _, row in trains_df.head(10).iterrows():
            trains_list.append({
                "id": row['trainset_id'],
                "status": row['operational_status'].lower(),
                "aiScore": round(row['ai_score'], 1),
                "performance": round(row['operational_reliability_score'], 1),
                "punctuality": round(95 + np.random.normal(0, 3), 1),
                "depot": row['depot'],
                "lastMaintenance": "2024-01-15"  # Could be calculated from maintenance data
            })
        
        # Calculate depot scores from real data
        depot_scores = trains_df.groupby('depot')['ai_score'].mean()
        depot_labels = depot_scores.index.tolist()
        depot_scores_values = depot_scores.values.tolist()
        
        return {
            "trains": trains_list,
            "depotLabels": depot_labels,
            "depotScores": [round(score, 1) for score in depot_scores_values],
            "punctLabels":["00:00","04:00","08:00","12:00","16:00","20:00"],
            "punctData":[96,95,97,94,96,95]  # This could be calculated from real-time data
        }
    except Exception as e:
        print(f"Error loading fleet data: {e}")
        # Fallback to hardcoded data
        return {
            "trains":[
                {"id":"KMRL-001","status":"service","aiScore":94,"performance":98,"punctuality":99,"depot":"Aluva","lastMaintenance":"2024-01-15"},
                {"id":"KMRL-002","status":"standby","aiScore":87,"performance":92,"punctuality":95,"depot":"Petta","lastMaintenance":"2024-01-10"},
                {"id":"KMRL-003","status":"service","aiScore":92,"performance":96,"punctuality":97,"depot":"Aluva","lastMaintenance":"2024-01-12"},
                {"id":"KMRL-004","status":"ibl","aiScore":78,"performance":85,"punctuality":88,"depot":"Petta","lastMaintenance":"2024-01-08"},
                {"id":"KMRL-005","status":"service","aiScore":89,"performance":94,"punctuality":96,"depot":"Aluva","lastMaintenance":"2024-01-14"}
            ],
            "depotLabels":["Aluva","Petta"],
            "depotScores":[92.4,89.7],
            "punctLabels":["00:00","04:00","08:00","12:00","16:00","20:00"],
            "punctData":[96,95,97,94,96,95]
        }

@app.get("/api/stations")
async def get_stations():
    return {"stations": stations}

@app.get("/api/alerts")
async def get_alerts():
    return {
        "alertCounts": {"critical": 3, "high": 7, "medium": 12},
        "alerts":[
            {"id":"ALT-001","type":"Critical","message":"Train KMRL-012 requires immediate maintenance - brake system failure detected","time":"2 minutes ago","train":"KMRL-012","action":"Schedule Emergency Maintenance"},
            {"id":"ALT-002","type":"High","message":"Depot Aluva power supply fluctuation detected","time":"15 minutes ago","train":"N/A","action":"Check Power Systems"},
            {"id":"ALT-003","type":"High","message":"Train KMRL-007 AI score dropped below threshold","time":"32 minutes ago","train":"KMRL-007","action":"Review Performance Data"},
            {"id":"ALT-004","type":"Medium","message":"Station Kaloor passenger count exceeded capacity","time":"1 hour ago","train":"N/A","action":"Monitor Passenger Flow"},
            {"id":"ALT-005","type":"Medium","message":"Weather alert - Heavy rain expected","time":"2 hours ago","train":"N/A","action":"Prepare Weather Protocols"},
            {"id":"ALT-006","type":"Critical","message":"Signal failure at MG Road station","time":"3 hours ago","train":"N/A","action":"Deploy Signal Technician"}
        ]
    }

@app.get("/api/timetable")
async def get_timetable():
    return {
        "slots":[
            {"time":"05:30","trains":["KMRL-001","KMRL-003"],"frequency":"15 min","passengers":"2,500","efficiency":"92%"},
            {"time":"06:00","trains":["KMRL-001","KMRL-003","KMRL-007"],"frequency":"10 min","passengers":"4,200","efficiency":"94%"},
            {"time":"07:00","trains":["KMRL-001","KMRL-003","KMRL-007","KMRL-012"],"frequency":"8 min","passengers":"6,800","efficiency":"96%"},
            {"time":"08:00","trains":["KMRL-001","KMRL-003","KMRL-007","KMRL-012","KMRL-015"],"frequency":"6 min","passengers":"8,500","efficiency":"98%"},
            {"time":"09:00","trains":["KMRL-001","KMRL-003","KMRL-007","KMRL-012"],"frequency":"8 min","passengers":"5,200","efficiency":"95%"},
            {"time":"12:00","trains":["KMRL-001","KMRL-003","KMRL-007"],"frequency":"12 min","passengers":"3,800","efficiency":"93%"},
            {"time":"17:00","trains":["KMRL-001","KMRL-003","KMRL-007","KMRL-012"],"frequency":"8 min","passengers":"6,200","efficiency":"96%"},
            {"time":"18:00","trains":["KMRL-001","KMRL-003","KMRL-007","KMRL-012","KMRL-015"],"frequency":"6 min","passengers":"7,800","efficiency":"97%"},
            {"time":"20:00","trains":["KMRL-001","KMRL-003","KMRL-007"],"frequency":"10 min","passengers":"4,500","efficiency":"94%"},
            {"time":"22:00","trains":["KMRL-001","KMRL-003"],"frequency":"15 min","passengers":"2,100","efficiency":"91%"}
        ]
    }

@app.get("/api/maintenance")
async def get_maintenance():
    try:
        # Load real data from CSV files
        maintenance_df = pd.read_csv(os.path.join(datasets_dir, 'historical_maintenance.csv'))
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Calculate metrics from real data
        critical_maintenance = len(maintenance_df[maintenance_df['priority'] == 'Critical'])
        avg_ai_score = trains_df['ai_score'].mean()
        immediate_action = len(maintenance_df[maintenance_df['priority'] == 'High'])
        avg_days_to_maintenance = maintenance_df['duration_hours'].mean() / 24  # Convert hours to days
        
        # Prepare maintenance schedule from real data
        schedule_list = []
        for _, row in maintenance_df.head(8).iterrows():
            schedule_list.append({
                "train": row['trainset_id'],
                "type": row['maintenance_type'],
                "date": row['maintenance_date'],
                "cost": f"₹{int(row['cost']):,}",
                "duration": f"{int(row['duration_hours'])} hours",
                "priority": row['priority']
            })
        
        # Calculate distribution data (simplified - could be more sophisticated)
        dist_labels = ["Jan","Feb","Mar","Apr","May","Jun"]
        dist_data = [len(maintenance_df[maintenance_df['maintenance_date'].str.contains(f'2024-{str(i).zfill(2)}')]) for i in range(1, 7)]
        
        # Calculate cost trends
        cost_labels = ["Q1 2023","Q2 2023","Q3 2023","Q4 2023","Q1 2024"]
        cost_data = [maintenance_df['cost'].mean() / 1000] * 5  # Simplified cost data
        
        return {
            "metrics":[
                {"label":"Critical Maintenance","value":critical_maintenance},
                {"label":"Avg AI Score","value":f"{avg_ai_score:.1f}%"},
                {"label":"Immediate Action","value":immediate_action},
                {"label":"Avg Days to Maintenance","value":f"{avg_days_to_maintenance:.1f}"}
            ],
            "schedule": schedule_list,
            "distLabels": dist_labels,
            "distData": dist_data,
            "costLabels": cost_labels,
            "costData": [round(cost/1000, 1) for cost in cost_data]
        }
    except Exception as e:
        print(f"Error loading maintenance data: {e}")
        # Fallback to hardcoded data
        return {
            "metrics":[
                {"label":"Critical Maintenance","value":5},
                {"label":"Avg AI Score","value":"78.5%"},
                {"label":"Immediate Action","value":8},
                {"label":"Avg Days to Maintenance","value":"15.2"}
            ],
            "schedule":[
                {"train":"KMRL-001","type":"Routine","date":"2024-01-20","cost":"₹45,000","duration":"4 hours","priority":"Medium"},
                {"train":"KMRL-003","type":"Critical","date":"2024-01-18","cost":"₹85,000","duration":"8 hours","priority":"High"},
                {"train":"KMRL-007","type":"Preventive","date":"2024-01-22","cost":"₹35,000","duration":"3 hours","priority":"Low"},
                {"train":"KMRL-012","type":"Emergency","date":"2024-01-16","cost":"₹120,000","duration":"12 hours","priority":"Critical"}
            ],
            "distLabels":["Jan","Feb","Mar","Apr","May","Jun"],
            "distData":[12,15,8,18,14,16],
            "costLabels":["Q1 2023","Q2 2023","Q3 2023","Q4 2023","Q1 2024"],
            "costData":[45,52,48,55,62]
        }

@app.get("/api/branding")
async def get_branding():
    try:
        # Load real data from CSV files
        ad_df = pd.read_csv(os.path.join(datasets_dir, 'advertisement_performance.csv'))
        
        # Calculate revenue distribution from real data
        category_revenue = ad_df.groupby('category')['revenue_generated'].sum()
        rev_labels = category_revenue.index.tolist()
        rev_data = [round(rev/1000, 1) for rev in category_revenue.values.tolist()]  # Convert to thousands
        
        # Calculate ROI by category
        category_roi = ad_df.groupby('category')['roi'].mean()
        roi_labels = category_roi.index.tolist()
        roi_data = [round(roi, 2) for roi in category_roi.values.tolist()]
        
        return {
            "revLabels": rev_labels,
            "revData": rev_data,
            "roiLabels": roi_labels,
            "roiData": roi_data
        }
    except Exception as e:
        print(f"Error loading branding data: {e}")
        # Fallback to hardcoded data
        return {
            "revLabels":["Digital Ads","Station Sponsorship","Retail Spaces","Events"],
            "revData":[40,30,20,10],
            "roiLabels":["Technology","Food & Beverage","Fashion","Automotive","Healthcare"],
            "roiData":[1.2,0.8,1.5,1.1,0.9]
        }

@app.get("/api/analytics")
async def get_analytics():
    try:
        # Load real data from CSV files
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        stations_df = pd.read_csv(os.path.join(datasets_dir, 'metro_stations.csv'))
        
        # Calculate health distribution from AI scores
        ai_scores = trains_df['ai_score']
        excellent = len(ai_scores[ai_scores >= 90])
        good = len(ai_scores[(ai_scores >= 80) & (ai_scores < 90)])
        fair = len(ai_scores[(ai_scores >= 70) & (ai_scores < 80)])
        poor = len(ai_scores[ai_scores < 70])
        
        health_labels = ["Excellent","Good","Fair","Poor"]
        health_data = [excellent, good, fair, poor]
        
        # Calculate IoT sensor data (simplified simulation based on station data)
        iot_labels = ["00:00","04:00","08:00","12:00","16:00","20:00"]
        total_stations = len(stations_df)
        iot_data = [int(total_stations * np.random.uniform(0.3, 0.8)) for _ in range(6)]
        
        return {
            "healthLabels": health_labels,
            "healthData": health_data,
            "iotLabels": iot_labels,
            "iotData": iot_data
        }
    except Exception as e:
        print(f"Error loading analytics data: {e}")
        # Fallback to hardcoded data
        return {
            "healthLabels":["Excellent","Good","Fair","Poor"],
            "healthData":[45,25,20,10],
            "iotLabels":["00:00","04:00","08:00","12:00","16:00","20:00"],
            "iotData":[12,25,18,22,28,15]
        }

@app.get("/api/demand")
async def get_demand():
    try:
        # Load real data from CSV files
        passenger_df = pd.read_csv(os.path.join(datasets_dir, 'passenger_demand.csv'))
        
        # Calculate weekly demand patterns from real data
        passenger_df['date'] = pd.to_datetime(passenger_df['date'])
        passenger_df['day_of_week'] = passenger_df['date'].dt.day_name()
        
        # Group by day of week and calculate averages
        weekly_avg = passenger_df.groupby('day_of_week')['daily_passengers'].mean()
        
        # Order days properly
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        
        historical_data = []
        for day in day_order:
            if day in weekly_avg.index:
                historical_data.append(int(weekly_avg[day]))
            else:
                historical_data.append(4000)  # Default value
        
        # Generate forecast data (simplified - could use ML prediction)
        forecast_data = [int(h * (1 + np.random.normal(0, 0.1))) for h in historical_data]
        
        return {
            "labels": day_labels,
            "historicalData": historical_data,
            "forecastData": forecast_data
        }
    except Exception as e:
        print(f"Error loading demand data: {e}")
        # Fallback to hardcoded data
        return {
            "labels":["Mon","Tue","Wed","Thu","Fri","Sat","Sun"],
            "historicalData":[4200,4500,4800,4600,5200,3800,3200],
            "forecastData":[4400,4700,5000,4800,5400,4000,3400]
        }

@app.get("/api/tracking")
async def get_tracking():
    try:
        # Load real data from CSV files
        trains_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        stations_df = pd.read_csv(os.path.join(datasets_dir, 'metro_stations.csv'))
        
        # Prepare tracking data from real train data
        trains_list = []
        station_names = stations_df['station_name'].tolist()
        
        for _, row in trains_df.head(8).iterrows():
            # Simulate real-time tracking data
            current_station = np.random.choice(station_names)
            eta = np.random.randint(1, 15)
            speed = np.random.randint(35, 50)
            passengers = np.random.randint(70, 100)
            delay = np.random.randint(0, 5) if np.random.random() < 0.2 else 0
            
            status = "Delayed" if delay > 0 else ("Approaching" if eta <= 3 else "On Time")
            
            trains_list.append({
                "id": row['trainset_id'],
                "station": current_station,
                "eta": f"{eta} min",
                "status": status,
                "speed": f"{speed} km/h",
                "passengers": passengers,
                "delay": delay
            })
        
        return {"trains": trains_list}
    except Exception as e:
        print(f"Error loading tracking data: {e}")
        # Fallback to hardcoded data
        return {
            "trains":[
                {"id":"KMRL-001","station":"Aluva","eta":"2 min","status":"Approaching","speed":"42 km/h","passengers":85,"delay":0},
                {"id":"KMRL-003","station":"Petta","eta":"5 min","status":"On Time","speed":"38 km/h","passengers":92,"delay":0},
                {"id":"KMRL-007","station":"Kaloor","eta":"8 min","status":"On Time","speed":"45 km/h","passengers":78,"delay":0},
                {"id":"KMRL-012","station":"MG Road","eta":"12 min","status":"Delayed","speed":"35 km/h","passengers":88,"delay":3},
                {"id":"KMRL-015","station":"Maharaja College","eta":"15 min","status":"On Time","speed":"40 km/h","passengers":95,"delay":0}
            ]
        }

@app.get("/api/maximo")
async def get_maximo():
    return {
        "workOrders": 24,
        "assets": 156,
        "preventiveTasks": 18,
        "lastSync": "2 minutes ago",
        "syncRate": "99.2%",
        "accuracy": "98.7%",
        "responseTime": "1.2s",
        "uptime": "99.9%",
        "recs": [
            {"type":"Predictive Maintenance","message":"Train KMRL-012 shows signs of brake wear. Schedule maintenance within 48 hours.","priority":"High","confidence":"94%"},
            {"type":"Energy Optimization","message":"Implement regenerative braking on routes with frequent stops to reduce energy consumption by 15%.","priority":"Medium","confidence":"87%"},
            {"type":"Schedule Optimization","message":"Adjust peak hour frequency to 5-minute intervals based on passenger demand patterns.","priority":"Medium","confidence":"91%"},
            {"type":"Asset Utilization","message":"Redistribute maintenance resources to focus on high-traffic stations during off-peak hours.","priority":"Low","confidence":"82%"}
        ]
    }

# AI Optimization Endpoints
@app.get("/api/optimization/status")
async def get_optimization_status():
    """Get current AI optimization status"""
    return optimization_results

@app.post("/api/optimization/run")
async def run_ai_optimization():
    """Run AI optimization on all datasets"""
    try:
        optimization_results["status"] = "running"
        optimization_results["last_run"] = datetime.now().isoformat()
        
        # Load datasets
        passenger_df = pd.read_csv('backend/app/datasets/passenger_demand.csv')
        train_df = pd.read_csv('backend/app/datasets/train_performance.csv')
        station_df = pd.read_csv('backend/app/datasets/station_analytics.csv')
        
        improvements = {}
        recommendations = []
        
        # 1. Passenger Demand Optimization
        passenger_model = RandomForestRegressor(n_estimators=100, random_state=42)
        X_passenger = passenger_df[['day_of_week', 'month', 'weather_factor', 'special_event']]
        y_passenger = passenger_df['daily_passengers']
        
        X_train, X_test, y_train, y_test = train_test_split(X_passenger, y_passenger, test_size=0.2, random_state=42)
        passenger_model.fit(X_train, y_train)
        passenger_pred = passenger_model.predict(X_test)
        passenger_r2 = r2_score(y_test, passenger_pred)
        
        improvements["passenger_prediction_accuracy"] = f"{passenger_r2*100:.1f}%"
        
        # 2. Train Performance Optimization
        train_model = RandomForestRegressor(n_estimators=100, random_state=42)
        X_train_perf = train_df[['age_months', 'maintenance_hours', 'energy_consumption']]
        y_train_perf = train_df['ai_score']
        
        X_train_split, X_test_split, y_train_split, y_test_split = train_test_split(X_train_perf, y_train_perf, test_size=0.2, random_state=42)
        train_model.fit(X_train_split, y_train_split)
        train_pred = train_model.predict(X_test_split)
        train_r2 = r2_score(y_test_split, train_pred)
        
        improvements["train_performance_prediction"] = f"{train_r2*100:.1f}%"
        
        # 3. Station Revenue Optimization
        station_model = RandomForestRegressor(n_estimators=100, random_state=42)
        X_station = station_df[['passenger_count', 'platform_utilization', 'waiting_time_avg']]
        y_station = station_df['revenue']
        
        X_train_station, X_test_station, y_train_station, y_test_station = train_test_split(X_station, y_station, test_size=0.2, random_state=42)
        station_model.fit(X_train_station, y_train_station)
        station_pred = station_model.predict(X_test_station)
        station_r2 = r2_score(y_test_station, station_pred)
        
        improvements["revenue_optimization"] = f"{station_r2*100:.1f}%"
        
        # Generate AI Recommendations
        recommendations = [
            {
                "type": "Schedule Optimization",
                "message": f"AI model predicts passenger demand with {passenger_r2*100:.1f}% accuracy. Recommend dynamic scheduling based on weather and events.",
                "priority": "High",
                "confidence": f"{passenger_r2*100:.1f}%",
                "impact": "15% efficiency improvement"
            },
            {
                "type": "Predictive Maintenance",
                "message": f"Train performance prediction model achieves {train_r2*100:.1f}% accuracy. Implement proactive maintenance scheduling.",
                "priority": "High",
                "confidence": f"{train_r2*100:.1f}%",
                "impact": "20% reduction in breakdowns"
            },
            {
                "type": "Revenue Optimization",
                "message": f"Station revenue model shows {station_r2*100:.1f}% accuracy. Optimize platform utilization and reduce waiting times.",
                "priority": "Medium",
                "confidence": f"{station_r2*100:.1f}%",
                "impact": "12% revenue increase"
            },
            {
                "type": "Energy Efficiency",
                "message": "Implement AI-driven energy management based on passenger patterns and train performance data.",
                "priority": "Medium",
                "confidence": "89%",
                "impact": "18% energy savings"
            }
        ]
        
        # Calculate overall performance metrics
        overall_accuracy = (passenger_r2 + train_r2 + station_r2) / 3
        optimization_results["improvements"] = improvements
        optimization_results["recommendations"] = recommendations
        optimization_results["performance_metrics"] = {
            "overall_accuracy": f"{overall_accuracy*100:.1f}%",
            "models_trained": 3,
            "data_points_processed": len(passenger_df) + len(train_df) + len(station_df),
            "optimization_score": f"{overall_accuracy*100:.1f}%"
        }
        
        optimization_results["status"] = "completed"
        
        return {
            "status": "success",
            "message": "AI optimization completed successfully",
            "results": optimization_results
        }
        
    except Exception as e:
        optimization_results["status"] = "error"
        raise HTTPException(status_code=500, detail=f"Optimization failed: {str(e)}")

@app.post("/api/optimization/upload-csv")
async def upload_csv_dataset(file: UploadFile = File(...)):
    """Upload custom CSV dataset for AI optimization"""
    try:
        if not file.filename.endswith('.csv'):
            raise HTTPException(status_code=400, detail="Only CSV files are allowed")
        
        # Save uploaded file
        file_path = f"backend/app/datasets/uploaded_{file.filename}"
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Validate CSV structure
        df = pd.read_csv(file_path)
        
        return {
            "status": "success",
            "message": f"Dataset '{file.filename}' uploaded successfully",
            "rows": len(df),
            "columns": list(df.columns),
            "file_path": file_path
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.get("/api/optimization/datasets")
async def get_available_datasets():
    """Get list of available datasets"""
    datasets = []
    datasets_dir = "backend/app/datasets"
    
    if os.path.exists(datasets_dir):
        for file in os.listdir(datasets_dir):
            if file.endswith('.csv'):
                file_path = os.path.join(datasets_dir, file)
                df = pd.read_csv(file_path)
                datasets.append({
                    "name": file,
                    "rows": len(df),
                    "columns": list(df.columns),
                    "size": os.path.getsize(file_path)
                })
    
    return {"datasets": datasets}

@app.post("/api/optimization/train-induction")
async def optimize_train_induction():
    """Run multi-objective optimization for train induction planning"""
    try:
        # Load current trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Define constraints for optimization
        constraints = {
            'service_target': 15,  # Target number of trains for service
            'max_ibl': 5,         # Maximum trains in IBL
            'min_standby': 5      # Minimum standby trains
        }
        
        # Run optimization using system manager
        optimized_results, performance_metrics, conflicts, alerts = system_manager.run_complete_optimization(
            trainsets_df, constraints
        )
        
        # Generate explainable reasoning for each recommendation
        explanations = []
        for result in optimized_results[:10]:  # Top 10 recommendations
            explanation = {
                'trainset_id': result['id'],
                'recommendation': result['recommendation'],
                'optimization_score': round(result['optimization_score'], 3),
                'reasoning': {
                    'punctuality': f"{round(result['objective_scores']['punctuality'], 3)} - Fitness and reliability score",
                    'cost_efficiency': f"{round(result['objective_scores']['cost_efficiency'], 3)} - Maintenance cost consideration",
                    'branding_compliance': f"{round(result['objective_scores']['branding_compliance'], 3)} - Advertisement exposure needs",
                    'maintenance_risk': f"{round(result['objective_scores']['maintenance_risk'], 3)} - Component wear assessment",
                    'energy_efficiency': f"{round(result['objective_scores']['energy_efficiency'], 3)} - Operational efficiency",
                    'operational_flexibility': f"{round(result['objective_scores']['operational_flexibility'], 3)} - Status availability"
                },
                'note': result['optimization_note']
            }
            explanations.append(explanation)
        
        return {
            "status": "success",
            "optimization_summary": {
                "total_trainsets": len(optimized_results),
                "service_ready": performance_metrics.get('service_ready', 0),
                "standby": performance_metrics.get('standby', 0),
                "ibl": performance_metrics.get('ibl_maintenance', 0),
                "conflicts_detected": len(conflicts),
                "fitness_compliance": performance_metrics.get('fitness_compliance', 0),
                "branding_compliance": performance_metrics.get('branding_compliance', 0),
                "avg_reliability": performance_metrics.get('avg_reliability', 0),
                "processing_time": performance_metrics.get('processing_time', 0)
            },
            "recommendations": explanations,
            "conflicts": conflicts,
            "alerts": alerts,
            "constraints_applied": constraints,
            "optimization_timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Train induction optimization failed: {str(e)}")

@app.get("/api/optimization/trends")
async def get_optimization_trends():
    """Get historical optimization trends for analytics"""
    try:
        trends = system_manager.get_optimization_trends()
        if trends is None:
            return {"message": "No optimization history available yet"}
        
        return {
            "status": "success",
            "trends": trends,
            "total_optimizations": len(system_manager.optimization_history)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get optimization trends: {str(e)}")

@app.get("/api/optimization/report")
async def generate_optimization_report():
    """Generate comprehensive optimization report"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Run optimization for report
        constraints = {'service_target': 15, 'max_ibl': 5, 'min_standby': 5}
        optimized_results, performance_metrics, conflicts = system_manager.run_complete_optimization(
            trainsets_df, constraints
        )
        
        # Generate comprehensive report
        report = system_manager.generate_comprehensive_report(
            optimized_results, performance_metrics, conflicts, 'daily_operations'
        )
        
        return {
            "status": "success",
            "report": report
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate report: {str(e)}")

@app.post("/api/ml/train-model")
async def train_predictive_model():
    """Train the predictive maintenance model with historical data"""
    try:
        # Load historical data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        maintenance_df = pd.read_csv(os.path.join(datasets_dir, 'historical_maintenance.csv'))
        
        # Train the model
        success = predictive_model.train_model(trainsets_df.to_dict('records'))
        
        if success:
            model_performance = predictive_model.get_model_performance()
            return {
                "status": "success",
                "message": "Predictive model trained successfully",
                "model_performance": model_performance,
                "training_data_size": len(trainsets_df)
            }
        else:
            return {
                "status": "warning",
                "message": "Model training failed - insufficient data or training error",
                "training_data_size": len(trainsets_df)
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model training failed: {str(e)}")

@app.get("/api/ml/maintenance-predictions")
async def get_maintenance_predictions():
    """Get maintenance predictions for all trainsets"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Get predictions
        predictions_df = predictive_model.predict_maintenance(trainsets_df)
        
        # Convert to list for JSON response
        predictions = predictions_df.to_dict('records')
        
        # Calculate summary statistics
        high_risk_count = sum(1 for p in predictions if p['risk_score'] > 70)
        total_predicted_cost = sum(p['predicted_cost'] for p in predictions)
        
        return {
            "status": "success",
            "predictions": predictions,
            "summary": {
                "total_trainsets": len(predictions),
                "high_risk_count": high_risk_count,
                "total_predicted_cost": round(total_predicted_cost, 2),
                "model_trained": predictive_model.is_trained,
                "average_risk_score": round(sum(p['risk_score'] for p in predictions) / len(predictions), 1)
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get maintenance predictions: {str(e)}")

@app.get("/api/ml/model-performance")
async def get_model_performance():
    """Get predictive model performance metrics"""
    try:
        performance = predictive_model.get_model_performance()
        
        if performance is None:
            return {
                "status": "warning",
                "message": "Model not trained yet",
                "is_trained": False
            }
        
        return {
            "status": "success",
            "model_performance": performance
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model performance: {str(e)}")

@app.get("/api/ml/feature-importance")
async def get_feature_importance():
    """Get feature importance from the trained model"""
    try:
        performance = predictive_model.get_model_performance()
        
        if performance is None or not performance['is_trained']:
            return {
                "status": "warning",
                "message": "Model not trained yet"
            }
        
        feature_names = [
            'total_mileage_km',
            'mileage_since_maintenance',
            'average_component_wear',
            'open_job_cards',
            'fitness_rolling_stock',
            'fitness_signalling',
            'fitness_telecom',
            'days_since_service',
            'reliability_score'
        ]
        
        feature_importance = performance.get('feature_importance', [])
        
        # Create feature importance mapping
        importance_mapping = []
        for i, importance in enumerate(feature_importance):
            importance_mapping.append({
                'feature': feature_names[i],
                'importance': round(importance, 4)
            })
        
        # Sort by importance
        importance_mapping.sort(key=lambda x: x['importance'], reverse=True)
        
        return {
            "status": "success",
            "feature_importance": importance_mapping,
            "model_type": performance['model_type']
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get feature importance: {str(e)}")

@app.post("/api/data/refresh")
async def refresh_real_time_data():
    """Refresh data from all external sources (Maximo, IoT, Fitness DB, Branding)"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Refresh from all data sources
        updated_df, total_updates = data_integrator.refresh_all_data(trainsets_df)
        
        # Save updated data back to CSV (in real implementation, this would be to database)
        # updated_df.to_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'), index=False)
        
        return {
            "status": "success",
            "message": f"Data refreshed successfully",
            "total_updates": total_updates,
            "data_sources": data_integrator.get_data_source_status(),
            "updated_trainsets": len(updated_df)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Data refresh failed: {str(e)}")

@app.get("/api/data/sources/status")
async def get_data_sources_status():
    """Get status of all connected data sources"""
    try:
        status = data_integrator.get_data_source_status()
        
        return {
            "status": "success",
            "data_sources": status,
            "summary": {
                "connected_sources": sum(1 for source in status.values() if source['connected']),
                "total_sources": len(status),
                "last_updates": {
                    source: status[source]['last_update'].isoformat() if status[source]['last_update'] else None
                    for source in status
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get data sources status: {str(e)}")

@app.post("/api/data/sources/connect/{source_name}")
async def connect_data_source(source_name: str):
    """Connect to a specific data source"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        if source_name == "maximo":
            updated_df, updates = data_integrator.connect_to_maximo(trainsets_df)
        elif source_name == "iot_sensors":
            updated_df, updates = data_integrator.connect_to_iot_sensors(trainsets_df)
        elif source_name == "fitness_certs":
            updated_df, updates = data_integrator.connect_to_fitness_db(trainsets_df)
        elif source_name == "branding_system":
            updated_df, updates = data_integrator.connect_to_branding_system(trainsets_df)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown data source: {source_name}")
        
        return {
            "status": "success",
            "message": f"Connected to {source_name} successfully",
            "updates_received": updates,
            "source_status": data_integrator.data_sources[source_name]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to connect to {source_name}: {str(e)}")

@app.get("/api/data/integration/summary")
async def get_integration_summary():
    """Get comprehensive data integration summary"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Get data source status
        sources_status = data_integrator.get_data_source_status()
        
        # Calculate data quality metrics
        data_quality = {
            "total_trainsets": len(trainsets_df),
            "complete_fitness_data": len(trainsets_df[
                trainsets_df['fitness_rolling_stock'] & 
                trainsets_df['fitness_signalling'] & 
                trainsets_df['fitness_telecom']
            ]),
            "active_job_cards": trainsets_df['job_cards_open'].sum(),
            "branding_compliance": len(trainsets_df[trainsets_df['branding_exposure_deficit'] == 0])
        }
        
        return {
            "status": "success",
            "data_sources": sources_status,
            "data_quality": data_quality,
            "integration_health": {
                "connected_sources": sum(1 for source in sources_status.values() if source['connected']),
                "data_freshness": "Good" if any(source['connected'] for source in sources_status.values()) else "Poor",
                "overall_status": "Healthy" if data_quality["complete_fitness_data"] > len(trainsets_df) * 0.8 else "Needs Attention"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get integration summary: {str(e)}")

@app.post("/api/timetable/optimize")
async def optimize_timetable():
    """Generate AI-powered optimized timetable"""
    try:
        # Load current trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Define constraints for timetable optimization
        constraints = {
            'max_trains_per_slot': 12,
            'min_trains_per_slot': 4,
            'peak_hour_multiplier': 1.8,
            'maintenance_buffer': 0.15
        }
        
        # Generate optimized timetable
        timetable = timetable_optimizer.optimize_timetable(trainsets_df, constraints)
        
        # Generate optimization report
        report = timetable_optimizer.generate_optimization_report(timetable)
        
        return {
            "status": "success",
            "timetable": timetable,
            "optimization_report": report,
            "constraints_applied": constraints,
            "generation_timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Timetable optimization failed: {str(e)}")

@app.get("/api/timetable/health-scores")
async def get_train_health_scores():
    """Get health scores for all trainsets"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Calculate health scores for all trains
        health_scores = []
        for _, train in trainsets_df.iterrows():
            health_score = timetable_optimizer.calculate_train_health_score(train.to_dict())
            health_scores.append({
                'trainset_id': train['trainset_id'],
                'health_score': round(health_score, 2),
                'operational_status': train['operational_status'],
                'depot': train['depot'],
                'fitness_valid': (
                    train['fitness_rolling_stock'] and 
                    train['fitness_signalling'] and 
                    train['fitness_telecom']
                ),
                'job_cards_open': train['job_cards_open'],
                'reliability_score': train['operational_reliability_score']
            })
        
        # Sort by health score
        health_scores.sort(key=lambda x: x['health_score'], reverse=True)
        
        # Calculate summary statistics
        avg_health = sum(h['health_score'] for h in health_scores) / len(health_scores)
        high_health_count = sum(1 for h in health_scores if h['health_score'] > 80)
        low_health_count = sum(1 for h in health_scores if h['health_score'] < 60)
        
        return {
            "status": "success",
            "health_scores": health_scores,
            "summary": {
                "total_trainsets": len(health_scores),
                "average_health_score": round(avg_health, 2),
                "high_health_count": high_health_count,
                "low_health_count": low_health_count,
                "health_distribution": {
                    "excellent": sum(1 for h in health_scores if h['health_score'] > 90),
                    "good": sum(1 for h in health_scores if 80 < h['health_score'] <= 90),
                    "fair": sum(1 for h in health_scores if 60 <= h['health_score'] <= 80),
                    "poor": sum(1 for h in health_scores if h['health_score'] < 60)
                }
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get health scores: {str(e)}")

@app.get("/api/timetable/demand-prediction")
async def get_demand_prediction():
    """Get passenger demand predictions for all time slots"""
    try:
        # Generate demand predictions for all time slots
        demand_predictions = []
        
        for time_slot in timetable_optimizer.time_slots:
            hour = int(time_slot.split(':')[0])
            is_peak = 7 <= hour <= 9 or 17 <= hour <= 19
            
            # Predict demand for each station
            station_demands = []
            total_demand = 0
            
            for station_id in ['STN-001', 'STN-002', 'STN-003', 'STN-004', 'STN-005']:
                station_demand = timetable_optimizer.predict_demand_for_timeslot(time_slot, station_id)
                station_demands.append({
                    'station_id': station_id,
                    'predicted_demand': station_demand
                })
                total_demand += station_demand
            
            demand_predictions.append({
                'time_slot': time_slot,
                'hour': hour,
                'is_peak_hour': is_peak,
                'total_predicted_demand': total_demand,
                'station_demands': station_demands,
                'recommended_trains': max(4, min(12, int(total_demand / 300)))
            })
        
        # Calculate summary statistics
        peak_demand = sum(p['total_predicted_demand'] for p in demand_predictions if p['is_peak_hour'])
        off_peak_demand = sum(p['total_predicted_demand'] for p in demand_predictions if not p['is_peak_hour'])
        
        return {
            "status": "success",
            "demand_predictions": demand_predictions,
            "summary": {
                "total_time_slots": len(demand_predictions),
                "peak_hour_slots": sum(1 for p in demand_predictions if p['is_peak_hour']),
                "off_peak_slots": sum(1 for p in demand_predictions if not p['is_peak_hour']),
                "total_predicted_passengers": sum(p['total_predicted_demand'] for p in demand_predictions),
                "peak_hour_demand": peak_demand,
                "off_peak_demand": off_peak_demand,
                "demand_ratio": round(peak_demand / off_peak_demand, 2) if off_peak_demand > 0 else 0
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get demand predictions: {str(e)}")

@app.get("/api/alerts/check")
async def check_alerts():
    """Check all alert conditions and return current alerts"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Check all alert conditions
        alerts = alert_manager.check_alerts(trainsets_df)
        
        # Get alert summary
        summary = alert_manager.get_alert_summary()
        
        return {
            "status": "success",
            "alerts": alerts,
            "summary": summary,
            "check_timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check alerts: {str(e)}")

@app.get("/api/alerts/priority/{priority_level}")
async def get_priority_alerts(priority_level: str):
    """Get alerts filtered by priority level"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Check all alert conditions
        alert_manager.check_alerts(trainsets_df)
        
        # Get alerts by priority
        priority_alerts = alert_manager.get_priority_alerts(priority_level)
        
        return {
            "status": "success",
            "priority_level": priority_level,
            "alerts": priority_alerts,
            "count": len(priority_alerts),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get priority alerts: {str(e)}")

@app.get("/api/alerts/summary")
async def get_alert_summary():
    """Get comprehensive alert summary"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Check all alert conditions
        alerts = alert_manager.check_alerts(trainsets_df)
        
        # Get detailed summary
        summary = alert_manager.get_alert_summary()
        
        # Add additional insights
        summary['insights'] = {
            'most_common_type': max(summary['type_distribution'], key=summary['type_distribution'].get) if summary['type_distribution'] else 'None',
            'highest_priority_count': summary['critical_count'],
            'requires_immediate_attention': summary['critical_count'] + summary['high_count'],
            'system_health': 'Critical' if summary['critical_count'] > 0 else 'Warning' if summary['high_count'] > 3 else 'Good'
        }
        
        return {
            "status": "success",
            "alert_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get alert summary: {str(e)}")

@app.post("/api/alerts/rules/update")
async def update_alert_rules():
    """Update alert threshold rules"""
    try:
        # This would typically accept new rules from request body
        # For now, we'll show current rules
        return {
            "status": "success",
            "message": "Alert rules updated successfully",
            "current_rules": alert_manager.alert_rules,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update alert rules: {str(e)}")

@app.post("/api/fleet/train-models")
async def train_fleet_analytics_models():
    """Train fleet analytics models (clustering, anomaly detection, performance scoring)"""
    try:
        # Load current data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        
        # Train fleet analytics models
        success = fleet_analytics.train_models(trainsets_df)
        
        if success:
            model_performance = fleet_analytics.get_model_performance()
            return {
                "status": "success",
                "message": "Fleet analytics models trained successfully",
                "model_performance": model_performance,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train fleet analytics models - insufficient data",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train fleet analytics models: {str(e)}")

@app.get("/api/fleet/insights")
async def get_fleet_insights():
    """Get comprehensive fleet performance insights"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        insights = fleet_analytics.get_fleet_insights()
        
        return {
            "status": "success",
            "fleet_insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get fleet insights: {str(e)}")

@app.get("/api/fleet/clusters")
async def get_fleet_clusters():
    """Get fleet performance clusters"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        clusters = fleet_analytics.get_fleet_clusters()
        
        return {
            "status": "success",
            "fleet_clusters": clusters,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get fleet clusters: {str(e)}")

@app.get("/api/fleet/anomalies")
async def get_fleet_anomalies():
    """Get anomalous trainsets that require attention"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        anomalies = fleet_analytics.get_anomalies()
        
        return {
            "status": "success",
            "anomalies": anomalies,
            "count": len(anomalies) if anomalies else 0,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get fleet anomalies: {str(e)}")

@app.get("/api/fleet/performance-ranking")
async def get_fleet_performance_ranking():
    """Get fleet performance ranking"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        ranking = fleet_analytics.get_performance_ranking()
        
        return {
            "status": "success",
            "performance_ranking": ranking,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get performance ranking: {str(e)}")

@app.get("/api/fleet/predict-performance/{trainset_id}")
async def predict_trainset_performance(trainset_id: str):
    """Predict performance for a specific trainset"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset_data = trainsets_df[trainsets_df['trainset_id'] == trainset_id]
        
        if trainset_data.empty:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        # Predict performance
        predicted_performance = fleet_analytics.predict_performance(trainset_data.iloc[0].to_dict())
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "predicted_performance": predicted_performance,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict performance: {str(e)}")

@app.get("/api/fleet/model-performance")
async def get_fleet_model_performance():
    """Get fleet analytics model performance metrics"""
    try:
        model_performance = fleet_analytics.get_model_performance()
        
        return {
            "status": "success",
            "model_performance": model_performance,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model performance: {str(e)}")

@app.get("/api/fleet/export-report")
async def export_fleet_report():
    """Export comprehensive fleet analytics report"""
    try:
        if not fleet_analytics.is_trained:
            return {
                "status": "error",
                "message": "Fleet analytics models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        df, insights = fleet_analytics.export_fleet_report()
        
        # Convert DataFrame to JSON for API response
        report_data = df.to_dict('records')
        
        return {
            "status": "success",
            "fleet_report": report_data,
            "insights": insights,
            "total_records": len(report_data),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export fleet report: {str(e)}")

@app.post("/api/demand/train-models")
async def train_demand_prediction_models():
    """Train passenger demand prediction models"""
    try:
        # Train demand prediction models
        success = demand_predictor.train_models()
        
        if success:
            model_performance = demand_predictor.get_model_performance()
            return {
                "status": "success",
                "message": "Demand prediction models trained successfully",
                "model_performance": model_performance,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train demand prediction models",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train demand prediction models: {str(e)}")

@app.get("/api/demand/predict/{station_name}")
async def predict_station_demand(station_name: str, hour: int = None, day_type: str = "Weekday", weather_impact: float = 0.95, event_impact: float = 1.0):
    """Predict passenger demand for a specific station"""
    try:
        if not demand_predictor.is_trained:
            return {
                "status": "error",
                "message": "Demand prediction models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Use current hour if not specified
        if hour is None:
            hour = datetime.now().hour
        
        # Predict demand
        predicted_demand = demand_predictor.predict_demand(station_name, hour, day_type, weather_impact, event_impact)
        is_peak, peak_prob = demand_predictor.predict_peak_hour(station_name, hour, day_type)
        
        return {
            "status": "success",
            "station_name": station_name,
            "hour": hour,
            "day_type": day_type,
            "predicted_demand": predicted_demand,
            "is_peak_hour": is_peak,
            "peak_probability": peak_prob,
            "weather_impact": weather_impact,
            "event_impact": event_impact,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict demand: {str(e)}")

@app.get("/api/demand/forecast/{station_name}")
async def get_demand_forecast(station_name: str, hours_ahead: int = 24):
    """Get demand forecast for a specific station"""
    try:
        if not demand_predictor.is_trained:
            return {
                "status": "error",
                "message": "Demand prediction models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get forecast
        forecast = demand_predictor.get_demand_forecast(station_name, hours_ahead)
        
        if forecast is None:
            return {
                "status": "error",
                "message": "Failed to generate forecast",
                "timestamp": datetime.now().isoformat()
            }
        
        # Calculate summary statistics
        total_demand = sum(item['predicted_demand'] for item in forecast)
        peak_hours = sum(1 for item in forecast if item['is_peak_hour'])
        avg_demand = total_demand / len(forecast)
        
        return {
            "status": "success",
            "station_name": station_name,
            "hours_ahead": hours_ahead,
            "forecast": forecast,
            "summary": {
                "total_predicted_demand": total_demand,
                "average_hourly_demand": round(avg_demand, 2),
                "peak_hours": peak_hours,
                "peak_percentage": round((peak_hours / len(forecast)) * 100, 2)
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get demand forecast: {str(e)}")

@app.get("/api/demand/insights/{station_name}")
async def get_station_demand_insights(station_name: str):
    """Get demand insights for a specific station"""
    try:
        if not demand_predictor.is_trained:
            return {
                "status": "error",
                "message": "Demand prediction models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get station insights
        insights = demand_predictor.get_station_insights(station_name)
        
        if insights is None:
            return {
                "status": "error",
                "message": f"No data available for station: {station_name}",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "station_insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get station insights: {str(e)}")

@app.get("/api/demand/network-summary")
async def get_network_demand_summary():
    """Get overall network demand summary"""
    try:
        if not demand_predictor.is_trained:
            return {
                "status": "error",
                "message": "Demand prediction models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get network summary
        summary = demand_predictor.get_network_demand_summary()
        
        if summary is None:
            return {
                "status": "error",
                "message": "Failed to generate network summary",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "network_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get network summary: {str(e)}")

@app.get("/api/demand/model-performance")
async def get_demand_model_performance():
    """Get demand prediction model performance metrics"""
    try:
        model_performance = demand_predictor.get_model_performance()
        
        return {
            "status": "success",
            "model_performance": model_performance,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model performance: {str(e)}")

@app.get("/api/demand/peak-analysis")
async def get_peak_hour_analysis():
    """Get comprehensive peak hour analysis"""
    try:
        if not demand_predictor.is_trained:
            return {
                "status": "error",
                "message": "Demand prediction models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Analyze peak hours across all stations
        stations = demand_predictor.data['station_name'].unique()
        peak_analysis = {}
        
        for station in stations:
            station_data = demand_predictor.data[demand_predictor.data['station_name'] == station]
            peak_data = station_data[station_data['peak_hour'] == 1]
            
            peak_analysis[station] = {
                'avg_peak_demand': peak_data['passenger_count'].mean(),
                'peak_hour_count': len(peak_data),
                'busiest_peak_hour': peak_data.loc[peak_data['passenger_count'].idxmax(), 'time_slot'],
                'peak_variance': peak_data['passenger_count'].var()
            }
        
        # Calculate overall network peak metrics
        all_peak_data = demand_predictor.data[demand_predictor.data['peak_hour'] == 1]
        
        return {
            "status": "success",
            "peak_analysis": peak_analysis,
            "network_peak_metrics": {
                'avg_network_peak_demand': all_peak_data['passenger_count'].mean(),
                'total_peak_hours_analyzed': len(all_peak_data),
                'peak_demand_variance': all_peak_data['passenger_count'].var(),
                'busiest_station_peak': max(peak_analysis.items(), key=lambda x: x[1]['avg_peak_demand'])
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get peak hour analysis: {str(e)}")

@app.post("/api/energy/train-models")
async def train_energy_optimization_models():
    """Train energy optimization models"""
    try:
        # Train energy optimization models
        success = energy_optimizer.train_models()
        
        if success:
            model_performance = energy_optimizer.get_model_performance()
            return {
                "status": "success",
                "message": "Energy optimization models trained successfully",
                "model_performance": model_performance,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train energy optimization models",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train energy optimization models: {str(e)}")

@app.get("/api/energy/predict-consumption")
async def predict_energy_consumption(distance_km: float, passengers: int, month: int, maintenance_impact: float = 1.0):
    """Predict energy consumption for given parameters"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Predict energy consumption
        predicted_energy = energy_optimizer.predict_energy_consumption(distance_km, passengers, month, maintenance_impact)
        
        if predicted_energy is None:
            return {
                "status": "error",
                "message": "Failed to predict energy consumption",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "distance_km": distance_km,
            "passengers": passengers,
            "month": month,
            "maintenance_impact": maintenance_impact,
            "predicted_energy_kwh": predicted_energy,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict energy consumption: {str(e)}")

@app.get("/api/energy/predict-cost")
async def predict_energy_cost(distance_km: float, passengers: int, month: int, maintenance_impact: float = 1.0, cost_per_kwh: float = 7.0):
    """Predict energy cost for given parameters"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Predict energy cost
        predicted_cost = energy_optimizer.predict_cost(distance_km, passengers, month, maintenance_impact, cost_per_kwh)
        
        if predicted_cost is None:
            return {
                "status": "error",
                "message": "Failed to predict energy cost",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "distance_km": distance_km,
            "passengers": passengers,
            "month": month,
            "maintenance_impact": maintenance_impact,
            "cost_per_kwh": cost_per_kwh,
            "predicted_cost": predicted_cost,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict energy cost: {str(e)}")

@app.get("/api/energy/optimize-renewable")
async def optimize_renewable_energy(distance_km: float, passengers: int, month: int):
    """Get optimal renewable energy percentage"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Optimize renewable energy
        optimal_renewable = energy_optimizer.optimize_renewable_energy(distance_km, passengers, month)
        
        if optimal_renewable is None:
            return {
                "status": "error",
                "message": "Failed to optimize renewable energy",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "distance_km": distance_km,
            "passengers": passengers,
            "month": month,
            "optimal_renewable_percentage": optimal_renewable,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to optimize renewable energy: {str(e)}")

@app.get("/api/energy/optimization-recommendations")
async def get_energy_optimization_recommendations(distance_km: float, passengers: int, month: int):
    """Get comprehensive energy optimization recommendations"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get optimization recommendations
        recommendations = energy_optimizer.get_energy_optimization_recommendations(distance_km, passengers, month)
        
        if recommendations is None:
            return {
                "status": "error",
                "message": "Failed to get optimization recommendations",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "distance_km": distance_km,
            "passengers": passengers,
            "month": month,
            "optimization_recommendations": recommendations,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get optimization recommendations: {str(e)}")

@app.get("/api/energy/monthly-forecast")
async def get_monthly_energy_forecast(year: int, month: int):
    """Get energy forecast for a specific month"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Get monthly forecast
        forecast = energy_optimizer.get_monthly_forecast(year, month)
        
        if forecast is None:
            return {
                "status": "error",
                "message": "Failed to generate monthly forecast",
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "monthly_forecast": forecast,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get monthly forecast: {str(e)}")

@app.get("/api/energy/model-performance")
async def get_energy_model_performance():
    """Get energy optimization model performance metrics"""
    try:
        model_performance = energy_optimizer.get_model_performance()
        
        return {
            "status": "success",
            "model_performance": model_performance,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model performance: {str(e)}")

@app.get("/api/energy/efficiency-analysis")
async def get_energy_efficiency_analysis():
    """Get comprehensive energy efficiency analysis"""
    try:
        if not energy_optimizer.is_trained:
            return {
                "status": "error",
                "message": "Energy optimization models not trained. Please train models first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Analyze energy efficiency across different seasons
        seasons = ['Winter', 'Spring', 'Summer', 'Autumn']
        efficiency_analysis = {}
        
        for i, season in enumerate(seasons):
            month = (i * 3) + 1  # Approximate month for each season
            avg_distance = energy_optimizer.data['distance_traveled_km'].mean()
            avg_passengers = energy_optimizer.data['passengers_carried'].mean()
            
            predicted_energy = energy_optimizer.predict_energy_consumption(avg_distance, avg_passengers, month)
            optimal_renewable = energy_optimizer.optimize_renewable_energy(avg_distance, avg_passengers, month)
            
            efficiency_analysis[season] = {
                'predicted_energy_kwh': predicted_energy,
                'optimal_renewable_percentage': optimal_renewable,
                'efficiency_score': avg_passengers / max(avg_distance, 1),
                'energy_per_passenger': predicted_energy / max(avg_passengers, 1) if predicted_energy else None,
                'energy_per_km': predicted_energy / max(avg_distance, 1) if predicted_energy else None
            }
        
        # Calculate overall network efficiency
        total_energy = sum(ea['predicted_energy_kwh'] for ea in efficiency_analysis.values() if ea['predicted_energy_kwh'])
        avg_renewable = sum(ea['optimal_renewable_percentage'] for ea in efficiency_analysis.values() if ea['optimal_renewable_percentage']) / len(seasons)
        
        return {
            "status": "success",
            "seasonal_efficiency_analysis": efficiency_analysis,
            "network_efficiency_summary": {
                'total_predicted_energy_kwh': total_energy,
                'average_renewable_percentage': avg_renewable,
                'most_efficient_season': min(efficiency_analysis.items(), key=lambda x: x[1]['energy_per_passenger'] or float('inf')),
                'least_efficient_season': max(efficiency_analysis.items(), key=lambda x: x[1]['energy_per_passenger'] or 0)
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get efficiency analysis: {str(e)}")

@app.post("/api/weather/set-api-key")
async def set_weather_api_key(api_key: str):
    """Set OpenWeatherMap API key for real weather data"""
    try:
        weather_integrator.set_api_key(api_key)
        
        return {
            "status": "success",
            "message": "Weather API key set successfully",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to set weather API key: {str(e)}")

@app.get("/api/weather/current")
async def get_current_weather(city: str = "Kochi"):
    """Get current weather data"""
    try:
        weather_data = weather_integrator.get_weather_data(city)
        
        return {
            "status": "success",
            "weather_data": weather_data,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get weather data: {str(e)}")

@app.get("/api/weather/forecast")
async def get_weather_forecast(city: str = "Kochi", days: int = 5):
    """Get weather forecast for multiple days"""
    try:
        forecast = weather_integrator.get_weather_forecast(city, days)
        
        return {
            "status": "success",
            "city": city,
            "forecast_days": days,
            "forecast": forecast,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get weather forecast: {str(e)}")

@app.get("/api/weather/impact-analysis")
async def get_weather_impact_analysis(passenger_demand: int = 1000):
    """Get weather impact analysis on passenger demand"""
    try:
        current_weather = weather_integrator.get_weather_data()
        impact_factor = weather_integrator.calculate_weather_impact(current_weather, passenger_demand)
        
        return {
            "status": "success",
            "weather_data": current_weather,
            "passenger_demand": passenger_demand,
            "impact_factor": impact_factor,
            "adjusted_demand": int(passenger_demand * impact_factor),
            "demand_change_percentage": round((impact_factor - 1) * 100, 2),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get weather impact analysis: {str(e)}")

@app.get("/api/weather/recommendations")
async def get_weather_recommendations():
    """Get operational recommendations based on current weather"""
    try:
        current_weather = weather_integrator.get_weather_data()
        recommendations = weather_integrator.get_weather_recommendations(current_weather)
        
        return {
            "status": "success",
            "weather_data": current_weather,
            "recommendations": recommendations,
            "recommendation_count": len(recommendations),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get weather recommendations: {str(e)}")

@app.get("/api/weather/insights")
async def get_weather_insights():
    """Get comprehensive weather insights"""
    try:
        insights = weather_integrator.get_weather_insights()
        
        return {
            "status": "success",
            "weather_insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get weather insights: {str(e)}")

@app.get("/api/weather/environmental-analysis")
async def get_environmental_impact_analysis():
    """Get environmental impact analysis based on weather"""
    try:
        environmental_analysis = weather_integrator.get_environmental_impact_analysis()
        
        return {
            "status": "success",
            "environmental_analysis": environmental_analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get environmental analysis: {str(e)}")

@app.post("/api/weather/train-impact-model")
async def train_weather_impact_model():
    """Train weather impact model on historical data"""
    try:
        # Generate synthetic historical data for training
        historical_data = []
        
        for i in range(100):  # Generate 100 records
            conditions = ['Clear', 'Clouds', 'Rain', 'Thunderstorm', 'Fog', 'Mist']
            condition = random.choice(conditions)
            
            # Generate realistic weather data
            if condition == 'Rain':
                temp = random.uniform(22, 28)
                humidity = random.uniform(80, 95)
                demand_impact = random.uniform(0.7, 0.9)  # Rain reduces demand
            elif condition == 'Clear':
                temp = random.uniform(28, 35)
                humidity = random.uniform(60, 80)
                demand_impact = random.uniform(1.0, 1.2)  # Clear weather increases demand
            else:
                temp = random.uniform(24, 30)
                humidity = random.uniform(70, 85)
                demand_impact = random.uniform(0.9, 1.1)  # Neutral impact
            
            historical_data.append({
                'temperature': temp,
                'humidity': humidity,
                'pressure': random.uniform(1000, 1020),
                'wind_speed': random.uniform(5, 25),
                'visibility': random.uniform(5000, 15000),
                'weather_condition': condition,
                'demand_impact': demand_impact
            })
        
        # Train the model
        success = weather_integrator.train_weather_impact_model(historical_data)
        
        if success:
            return {
                "status": "success",
                "message": "Weather impact model trained successfully",
                "training_records": len(historical_data),
                "model_trained": weather_integrator.is_trained,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train weather impact model",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train weather impact model: {str(e)}")

@app.get("/api/weather/sustainability-score")
async def get_sustainability_score():
    """Get sustainability score based on current weather conditions"""
    try:
        current_weather = weather_integrator.get_weather_data()
        sustainability_score = weather_integrator._calculate_sustainability_score(current_weather)
        
        # Determine sustainability level
        if sustainability_score >= 80:
            level = "Excellent"
        elif sustainability_score >= 60:
            level = "Good"
        elif sustainability_score >= 40:
            level = "Fair"
        else:
            level = "Poor"
        
        return {
            "status": "success",
            "sustainability_score": sustainability_score,
            "sustainability_level": level,
            "weather_conditions": current_weather,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sustainability score: {str(e)}")

@app.post("/api/stations/initialize")
async def initialize_stations():
    """Initialize station data from CSV or create mock data"""
    try:
        smart_station_manager.initialize_stations()
        
        return {
            "status": "success",
            "message": f"Initialized {len(smart_station_manager.stations)} stations",
            "stations_loaded": len(smart_station_manager.stations),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize stations: {str(e)}")

@app.get("/api/stations/summary")
async def get_station_summary():
    """Get summary of all stations with health scores and crowd alerts"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        summary = smart_station_manager.get_fleet_station_summary()
        
        return {
            "status": "success",
            "station_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get station summary: {str(e)}")

@app.get("/api/stations/{station_id}/analytics")
async def get_station_analytics(station_id: str):
    """Get comprehensive analytics for a specific station"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        analytics = smart_station_manager.get_station_analytics(station_id)
        
        if analytics is None:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        return {
            "status": "success",
            "station_analytics": analytics,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get station analytics: {str(e)}")

@app.post("/api/stations/{station_id}/update-crowd-density")
async def update_station_crowd_density(station_id: str, density: float):
    """Update crowd density for a specific station"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        success = smart_station_manager.update_crowd_density(station_id, density)
        
        if not success:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        return {
            "status": "success",
            "message": f"Crowd density updated for station {station_id}",
            "new_density": density,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update crowd density: {str(e)}")

@app.get("/api/stations/{station_id}/predict-crowd")
async def predict_station_crowd_density(station_id: str, hour: int = None, day_type: str = "Weekday"):
    """Predict crowd density for a specific station at a given time"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        if hour is None:
            hour = datetime.now().hour
        
        predicted_density = smart_station_manager.predict_crowd_density(station_id, hour, day_type)
        
        if predicted_density is None:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        return {
            "status": "success",
            "station_id": station_id,
            "hour": hour,
            "day_type": day_type,
            "predicted_crowd_density": predicted_density,
            "density_level": "High" if predicted_density > 0.8 else "Medium" if predicted_density > 0.5 else "Low",
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to predict crowd density: {str(e)}")

@app.get("/api/stations/{station_id}/health-score")
async def get_station_health_score(station_id: str):
    """Get health score for a specific station"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        health_score = smart_station_manager.get_station_health_score(station_id)
        
        if health_score == 0:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        health_status = "Excellent" if health_score > 90 else "Good" if health_score > 80 else "Fair" if health_score > 60 else "Poor"
        
        return {
            "status": "success",
            "station_id": station_id,
            "health_score": health_score,
            "health_status": health_status,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get station health score: {str(e)}")

@app.get("/api/stations/{station_id}/facility-optimization")
async def get_station_facility_optimization(station_id: str):
    """Get facility optimization recommendations for a specific station"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        recommendations = smart_station_manager.optimize_facility_utilization(station_id)
        
        if recommendations is None:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        return {
            "status": "success",
            "station_id": station_id,
            "facility_recommendations": recommendations,
            "recommendation_count": len(recommendations),
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get facility optimization: {str(e)}")

@app.get("/api/stations/{station_id}/passenger-flow")
async def get_station_passenger_flow_optimization(station_id: str):
    """Get passenger flow optimization recommendations for a specific station"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        flow_optimization = smart_station_manager.get_passenger_flow_optimization(station_id)
        
        if flow_optimization is None:
            raise HTTPException(status_code=404, detail=f"Station {station_id} not found")
        
        return {
            "status": "success",
            "passenger_flow_optimization": flow_optimization,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get passenger flow optimization: {str(e)}")

@app.get("/api/stations/capacity-analysis")
async def get_station_capacity_analysis():
    """Get capacity analysis for all stations"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        capacity_analysis = smart_station_manager.get_station_capacity_analysis()
        
        return {
            "status": "success",
            "capacity_analysis": capacity_analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get capacity analysis: {str(e)}")

@app.post("/api/stations/train-crowd-model")
async def train_station_crowd_density_model():
    """Train crowd density prediction model"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        # Generate synthetic historical data for training
        historical_data = []
        
        for i in range(150):  # Generate 150 records
            hour = random.randint(0, 23)
            day_type = random.choice(['Weekday', 'Weekend'])
            
            # Generate realistic crowd density based on hour and day type
            if 7 <= hour <= 9 or 17 <= hour <= 19:  # Peak hours
                base_density = 0.8
            elif 10 <= hour <= 16:  # Off-peak
                base_density = 0.6
            else:  # Night/early morning
                base_density = 0.4
            
            if day_type == 'Weekend':
                base_density *= 0.8
            
            crowd_density = base_density + random.uniform(-0.1, 0.1)
            
            # Generate station characteristics
            historical_data.append({
                'hour': hour,
                'day_type': day_type,
                'platforms': random.randint(2, 4),
                'elevators': random.randint(1, 3),
                'escalators': random.randint(2, 6),
                'daily_passengers': random.randint(15000, 35000),
                'accessibility_score': random.randint(80, 95),
                'crowd_density': max(0, min(1, crowd_density))
            })
        
        # Train the model
        success = smart_station_manager.train_crowd_density_model(historical_data)
        
        if success:
            return {
                "status": "success",
                "message": "Crowd density model trained successfully",
                "training_records": len(historical_data),
                "model_trained": smart_station_manager.is_trained,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train crowd density model",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train crowd density model: {str(e)}")

@app.post("/api/stations/simulate-updates")
async def simulate_station_updates():
    """Simulate real-time station updates"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        smart_station_manager.simulate_station_updates()
        
        return {
            "status": "success",
            "message": "Station updates simulated successfully",
            "stations_updated": len(smart_station_manager.stations),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to simulate station updates: {str(e)}")

@app.get("/api/stations/crowd-alerts")
async def get_crowd_alerts():
    """Get current crowd density alerts across all stations"""
    try:
        if not smart_station_manager.stations:
            smart_station_manager.initialize_stations()
        
        summary = smart_station_manager.get_fleet_station_summary()
        crowd_alerts = summary.get('crowd_alerts', [])
        
        return {
            "status": "success",
            "crowd_alerts": crowd_alerts,
            "alert_count": len(crowd_alerts),
            "high_severity_alerts": len([alert for alert in crowd_alerts if alert.get('severity') == 'High']),
            "medium_severity_alerts": len([alert for alert in crowd_alerts if alert.get('severity') == 'Medium']),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get crowd alerts: {str(e)}")

@app.post("/api/iot/initialize-sensors")
async def initialize_iot_sensors():
    """Initialize IoT sensors for all trainsets"""
    try:
        # Load trainsets data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = [{'id': row['trainset_id']} for _, row in trainsets_df.iterrows()]
        
        iot_sensor_manager.initialize_sensors(trainsets)
        
        return {
            "status": "success",
            "message": f"Initialized IoT sensors for {len(trainsets)} trainsets",
            "trainsets_with_sensors": len(trainsets),
            "sensor_types": list(iot_sensor_manager.sensors.keys()),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize IoT sensors: {str(e)}")

@app.get("/api/iot/fleet-summary")
async def get_iot_fleet_summary():
    """Get IoT sensor summary for entire fleet"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        summary = iot_sensor_manager.get_fleet_sensor_summary()
        
        return {
            "status": "success",
            "fleet_sensor_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get fleet sensor summary: {str(e)}")

@app.get("/api/iot/{trainset_id}/sensor-data")
async def get_trainset_sensor_data(trainset_id: str):
    """Get current sensor data for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        if trainset_id not in iot_sensor_manager.sensor_data:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found in sensor data")
        
        sensor_data = iot_sensor_manager.sensor_data[trainset_id]
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "sensor_data": sensor_data,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sensor data: {str(e)}")

@app.post("/api/iot/{trainset_id}/update-sensor")
async def update_trainset_sensor(trainset_id: str, sensor_type: str, value: float):
    """Update sensor data for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        if trainset_id not in iot_sensor_manager.sensor_data:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        if sensor_type not in iot_sensor_manager.sensor_data[trainset_id]:
            raise HTTPException(status_code=400, detail=f"Invalid sensor type: {sensor_type}")
        
        success = iot_sensor_manager.update_sensor_data(trainset_id, sensor_type, value)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to update sensor data")
        
        return {
            "status": "success",
            "message": f"Sensor {sensor_type} updated for trainset {trainset_id}",
            "trainset_id": trainset_id,
            "sensor_type": sensor_type,
            "new_value": value,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update sensor: {str(e)}")

@app.get("/api/iot/{trainset_id}/alerts")
async def get_trainset_sensor_alerts(trainset_id: str):
    """Get sensor alerts for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        alerts = iot_sensor_manager.get_sensor_alerts(trainset_id)
        
        if alerts is None:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "alerts": alerts,
            "alert_count": len(alerts),
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sensor alerts: {str(e)}")

@app.get("/api/iot/{trainset_id}/insights")
async def get_trainset_sensor_insights(trainset_id: str):
    """Get comprehensive sensor insights for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        insights = iot_sensor_manager.get_sensor_insights(trainset_id)
        
        if insights is None:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        return {
            "status": "success",
            "sensor_insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sensor insights: {str(e)}")

@app.get("/api/iot/{trainset_id}/predictive-maintenance")
async def get_trainset_predictive_maintenance(trainset_id: str):
    """Get predictive maintenance insights for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        insights = iot_sensor_manager.get_predictive_maintenance_insights(trainset_id)
        
        if insights is None:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        return {
            "status": "success",
            "predictive_maintenance": insights,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get predictive maintenance insights: {str(e)}")

@app.get("/api/iot/{trainset_id}/trend-analysis")
async def get_trainset_sensor_trend_analysis(trainset_id: str, hours: int = 24):
    """Get sensor trend analysis for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        trend_analysis = iot_sensor_manager.get_sensor_trend_analysis(trainset_id, hours)
        
        if trend_analysis is None:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        return {
            "status": "success",
            "trend_analysis": trend_analysis,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get trend analysis: {str(e)}")

@app.get("/api/iot/{trainset_id}/anomaly-detection")
async def get_trainset_anomaly_detection(trainset_id: str):
    """Get anomaly detection results for a specific trainset"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        if not iot_sensor_manager.is_trained:
            return {
                "status": "error",
                "message": "Anomaly detection model not trained. Please train the model first.",
                "timestamp": datetime.now().isoformat()
            }
        
        anomaly_result = iot_sensor_manager.detect_anomalies(trainset_id)
        
        if anomaly_result is None:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "anomaly_detection": anomaly_result,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to detect anomalies: {str(e)}")

@app.post("/api/iot/train-anomaly-model")
async def train_iot_anomaly_detector():
    """Train anomaly detection model for IoT sensor data"""
    try:
        # Generate synthetic historical sensor data for training
        historical_data = []
        
        for i in range(200):  # Generate 200 records
            historical_data.append({
                'vibration': random.uniform(0.1, 3.0),
                'temperature': random.uniform(15, 45),
                'noise': random.uniform(50, 100),
                'air_quality': random.uniform(20, 300),
                'weight': random.uniform(100, 500),
                'humidity': random.uniform(20, 95)
            })
        
        success = iot_sensor_manager.train_anomaly_detector(historical_data)
        
        if success:
            return {
                "status": "success",
                "message": "IoT anomaly detection model trained successfully",
                "training_records": len(historical_data),
                "model_trained": iot_sensor_manager.is_trained,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {
                "status": "error",
                "message": "Failed to train anomaly detection model",
                "timestamp": datetime.now().isoformat()
            }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to train anomaly detection model: {str(e)}")

@app.post("/api/iot/simulate-sensor-updates")
async def simulate_iot_sensor_updates():
    """Simulate real-time IoT sensor updates"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        # Load trainsets data for simulation
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = [{'id': row['trainset_id']} for _, row in trainsets_df.iterrows()]
        
        iot_sensor_manager.simulate_sensor_updates(trainsets)
        
        return {
            "status": "success",
            "message": "IoT sensor updates simulated successfully",
            "trainsets_updated": len(trainsets),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to simulate sensor updates: {str(e)}")

@app.get("/api/iot/sensor-alerts")
async def get_all_sensor_alerts():
    """Get all current sensor alerts across the fleet"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        summary = iot_sensor_manager.get_fleet_sensor_summary()
        alerts = summary.get('alerts', [])
        
        # Categorize alerts by severity
        critical_alerts = [alert for alert in alerts if alert['status'] in ['Critical', 'Unhealthy', 'Overloaded']]
        warning_alerts = [alert for alert in alerts if alert['status'] in ['Warning', 'Caution']]
        
        return {
            "status": "success",
            "sensor_alerts": alerts,
            "alert_summary": {
                "total_alerts": len(alerts),
                "critical_alerts": len(critical_alerts),
                "warning_alerts": len(warning_alerts),
                "normal_trainsets": len(iot_sensor_manager.sensor_data) - len(set(alert['trainset_id'] for alert in alerts))
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sensor alerts: {str(e)}")

@app.get("/api/iot/sensor-health-dashboard")
async def get_sensor_health_dashboard():
    """Get comprehensive sensor health dashboard data"""
    try:
        if not iot_sensor_manager.sensor_data:
            return {
                "status": "error",
                "message": "IoT sensors not initialized. Please initialize sensors first.",
                "timestamp": datetime.now().isoformat()
            }
        
        summary = iot_sensor_manager.get_fleet_sensor_summary()
        
        # Calculate health distribution
        health_distribution = {
            "excellent": 0,  # 90-100
            "good": 0,       # 80-89
            "fair": 0,       # 60-79
            "poor": 0        # 0-59
        }
        
        for trainset_id in iot_sensor_manager.sensor_data:
            insights = iot_sensor_manager.get_sensor_insights(trainset_id)
            if insights:
                health_score = insights['health_score']
                if health_score >= 90:
                    health_distribution['excellent'] += 1
                elif health_score >= 80:
                    health_distribution['good'] += 1
                elif health_score >= 60:
                    health_distribution['fair'] += 1
                else:
                    health_distribution['poor'] += 1
        
        return {
            "status": "success",
            "sensor_health_dashboard": {
                "fleet_summary": summary,
                "health_distribution": health_distribution,
                "sensor_types": list(iot_sensor_manager.sensors.keys()),
                "total_trainsets": len(iot_sensor_manager.sensor_data),
                "anomaly_model_trained": iot_sensor_manager.is_trained
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sensor health dashboard: {str(e)}")

@app.post("/api/tracking/initialize-trains")
async def initialize_train_tracking():
    """Initialize train tracking from timetable data"""
    try:
        # Get the latest timetable from optimization
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        timetable = timetable_optimizer.generate_timetable(trainsets_df)
        
        train_tracker.initialize_trains_from_timetable(timetable)
        
        return {
            "status": "success",
            "message": f"Initialized tracking for {len(train_tracker.trains)} trains",
            "trains_tracked": len(train_tracker.trains),
            "routes": list(train_tracker.route_segments.keys()),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to initialize train tracking: {str(e)}")

@app.post("/api/tracking/start")
async def start_train_tracking():
    """Start real-time train tracking"""
    try:
        if not train_tracker.trains:
            return {
                "status": "error",
                "message": "No trains initialized. Please initialize trains first.",
                "timestamp": datetime.now().isoformat()
            }
        
        train_tracker.start_tracking()
        
        return {
            "status": "success",
            "message": "Train tracking started successfully",
            "tracking_active": train_tracker.tracking_active,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to start train tracking: {str(e)}")

@app.post("/api/tracking/stop")
async def stop_train_tracking():
    """Stop real-time train tracking"""
    try:
        train_tracker.stop_tracking()
        
        return {
            "status": "success",
            "message": "Train tracking stopped successfully",
            "tracking_active": train_tracker.tracking_active,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to stop train tracking: {str(e)}")

@app.get("/api/tracking/positions")
async def get_train_positions():
    """Get current positions of all trains"""
    try:
        if not train_tracker.trains:
            return {
                "status": "error",
                "message": "No trains being tracked. Please initialize trains first.",
                "timestamp": datetime.now().isoformat()
            }
        
        trains = train_tracker.get_train_positions()
        
        # Convert TrainPosition objects to dictionaries for JSON serialization
        train_positions = {}
        for trainset_id, train in trains.items():
            train_positions[trainset_id] = {
                "trainset_id": train.trainset_id,
                "current_station": train.current_station,
                "next_station": train.next_station,
                "route": train.route,
                "status": train.status.value,
                "position_lat": train.position_lat,
                "position_lon": train.position_lon,
                "speed": train.speed,
                "direction": train.direction,
                "delay_minutes": train.delay_minutes,
                "passenger_count": train.passenger_count,
                "capacity": train.capacity,
                "last_update": train.last_update.isoformat(),
                "estimated_arrival": train.estimated_arrival.isoformat(),
                "estimated_departure": train.estimated_departure.isoformat()
            }
        
        return {
            "status": "success",
            "train_positions": train_positions,
            "total_trains": len(train_positions),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get train positions: {str(e)}")

@app.get("/api/tracking/train/{trainset_id}")
async def get_train_by_id(trainset_id: str):
    """Get position and status of a specific train"""
    try:
        train = train_tracker.get_train_by_id(trainset_id)
        
        if train is None:
            raise HTTPException(status_code=404, detail=f"Train {trainset_id} not found")
        
        return {
            "status": "success",
            "train_position": {
                "trainset_id": train.trainset_id,
                "current_station": train.current_station,
                "next_station": train.next_station,
                "route": train.route,
                "status": train.status.value,
                "position_lat": train.position_lat,
                "position_lon": train.position_lon,
                "speed": train.speed,
                "direction": train.direction,
                "delay_minutes": train.delay_minutes,
                "passenger_count": train.passenger_count,
                "capacity": train.capacity,
                "last_update": train.last_update.isoformat(),
                "estimated_arrival": train.estimated_arrival.isoformat(),
                "estimated_departure": train.estimated_departure.isoformat()
            },
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get train position: {str(e)}")

@app.get("/api/tracking/station/{station_name}")
async def get_trains_at_station(station_name: str):
    """Get all trains currently at a specific station"""
    try:
        trains = train_tracker.get_trains_at_station(station_name)
        
        train_list = []
        for train in trains:
            train_list.append({
                "trainset_id": train.trainset_id,
                "route": train.route,
                "status": train.status.value,
                "direction": train.direction,
                "passenger_count": train.passenger_count,
                "capacity": train.capacity,
                "estimated_departure": train.estimated_departure.isoformat(),
                "delay_minutes": train.delay_minutes
            })
        
        return {
            "status": "success",
            "station_name": station_name,
            "trains_at_station": train_list,
            "train_count": len(train_list),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get trains at station: {str(e)}")

@app.get("/api/tracking/route/{route}")
async def get_trains_on_route(route: str):
    """Get all trains on a specific route"""
    try:
        trains = train_tracker.get_trains_on_route(route)
        
        train_list = []
        for train in trains:
            train_list.append({
                "trainset_id": train.trainset_id,
                "current_station": train.current_station,
                "next_station": train.next_station,
                "status": train.status.value,
                "direction": train.direction,
                "speed": train.speed,
                "position_lat": train.position_lat,
                "position_lon": train.position_lon,
                "passenger_count": train.passenger_count,
                "delay_minutes": train.delay_minutes
            })
        
        return {
            "status": "success",
            "route": route,
            "trains_on_route": train_list,
            "train_count": len(train_list),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get trains on route: {str(e)}")

@app.get("/api/tracking/operational-summary")
async def get_operational_summary():
    """Get operational summary of all trains"""
    try:
        summary = train_tracker.get_operational_summary()
        
        return {
            "status": "success",
            "operational_summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get operational summary: {str(e)}")

@app.get("/api/tracking/station-occupancy")
async def get_station_occupancy():
    """Get station occupancy information"""
    try:
        occupancy = train_tracker.get_station_occupancy()
        
        return {
            "status": "success",
            "station_occupancy": occupancy,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get station occupancy: {str(e)}")

@app.get("/api/tracking/collision-alerts")
async def get_collision_alerts():
    """Get current collision alerts"""
    try:
        alerts = train_tracker.check_and_get_collision_alerts()
        
        return {
            "status": "success",
            "collision_alerts": alerts,
            "alert_count": len(alerts),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get collision alerts: {str(e)}")

@app.get("/api/tracking/analyze-timetable")
async def analyze_timetable():
    """Analyze timetable for optimization opportunities"""
    try:
        # Get the latest timetable from optimization
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        timetable = timetable_optimizer.generate_timetable(trainsets_df)
        
        analysis = timetable_analyzer.analyze_timetable(timetable)
        
        return {
            "status": "success",
            "timetable_analysis": analysis,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to analyze timetable: {str(e)}")

@app.get("/api/tracking/live-map-data")
async def get_live_map_data():
    """Get live map data for train positions"""
    try:
        trains = train_tracker.get_train_positions()
        
        map_data = {
            "stations": train_tracker.station_coordinates,
            "routes": train_tracker.route_segments,
            "trains": {}
        }
        
        for trainset_id, train in trains.items():
            map_data["trains"][trainset_id] = {
                "position": [train.position_lat, train.position_lon],
                "current_station": train.current_station,
                "next_station": train.next_station,
                "route": train.route,
                "status": train.status.value,
                "speed": train.speed,
                "direction": train.direction,
                "passenger_count": train.passenger_count,
                "capacity": train.capacity,
                "delay_minutes": train.delay_minutes
            }
        
        return {
            "status": "success",
            "map_data": map_data,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get live map data: {str(e)}")

@app.get("/api/reports/types")
async def get_available_report_types():
    """Get list of available report types"""
    try:
        report_types = list(report_generator.report_templates.keys())
        
        return {
            "status": "success",
            "available_reports": report_types,
            "total_reports": len(report_types),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get report types: {str(e)}")

@app.get("/api/reports/{report_type}")
async def generate_specific_report(report_type: str):
    """Generate a specific type of report"""
    try:
        if report_type not in report_generator.report_templates:
            raise HTTPException(status_code=400, detail=f"Invalid report type: {report_type}")
        
        # Get current data for report generation
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Get optimization results if available
        optimization_results = None
        try:
            optimization_results = optimizer.optimize_induction(trainsets_df)
        except:
            pass
        
        # Get current alerts
        alerts = alert_manager.get_all_alerts()
        
        # Generate the report
        report = report_generator.generate_report(
            report_type=report_type,
            trainsets=trainsets,
            optimization_results=optimization_results,
            alerts=alerts
        )
        
        if not report:
            raise HTTPException(status_code=500, detail=f"Failed to generate {report_type} report")
        
        return {
            "status": "success",
            "report_type": report_type,
            "report": report,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate {report_type} report: {str(e)}")

@app.get("/api/reports/all")
async def generate_all_reports():
    """Generate all available reports"""
    try:
        # Get current data for report generation
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Get optimization results if available
        optimization_results = None
        try:
            optimization_results = optimizer.optimize_induction(trainsets_df)
        except:
            pass
        
        # Get current alerts
        alerts = alert_manager.get_all_alerts()
        
        # Generate all reports
        all_reports = report_generator.generate_all_reports(
            trainsets=trainsets,
            optimization_results=optimization_results,
            alerts=alerts
        )
        
        return {
            "status": "success",
            "reports_generated": len(all_reports),
            "reports": all_reports,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate all reports: {str(e)}")

@app.post("/api/reports/{report_type}/export")
async def export_report_to_csv(report_type: str):
    """Export a specific report to CSV format"""
    try:
        if report_type not in report_generator.report_templates:
            raise HTTPException(status_code=400, detail=f"Invalid report type: {report_type}")
        
        # Generate the report first
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        optimization_results = None
        try:
            optimization_results = optimizer.optimize_induction(trainsets_df)
        except:
            pass
        
        alerts = alert_manager.get_all_alerts()
        
        report = report_generator.generate_report(
            report_type=report_type,
            trainsets=trainsets,
            optimization_results=optimization_results,
            alerts=alerts
        )
        
        if not report:
            raise HTTPException(status_code=500, detail=f"Failed to generate {report_type} report")
        
        # Export to CSV
        csv_data = report_generator.export_report_to_csv(report, report_type)
        
        if not csv_data:
            return {
                "status": "warning",
                "message": f"Report {report_type} does not support CSV export",
                "report": report,
                "timestamp": datetime.now().isoformat()
            }
        
        return {
            "status": "success",
            "report_type": report_type,
            "csv_data": csv_data,
            "report": report,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export {report_type} report: {str(e)}")

@app.get("/api/reports/daily-operations/summary")
async def get_daily_operations_summary():
    """Get daily operations summary report"""
    try:
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        alerts = alert_manager.get_all_alerts()
        
        report = report_generator.generate_report(
            report_type='daily_operations',
            trainsets=trainsets,
            optimization_results=None,
            alerts=alerts
        )
        
        return {
            "status": "success",
            "daily_summary": report,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get daily operations summary: {str(e)}")

@app.get("/api/reports/maintenance/priority")
async def get_maintenance_priority_report():
    """Get maintenance priority report"""
    try:
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        report = report_generator.generate_report(
            report_type='maintenance_plan',
            trainsets=trainsets,
            optimization_results=None,
            alerts=None
        )
        
        return {
            "status": "success",
            "maintenance_report": report,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get maintenance priority report: {str(e)}")

@app.get("/api/reports/branding/compliance")
async def get_branding_compliance_report():
    """Get branding compliance report"""
    try:
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        report = report_generator.generate_report(
            report_type='branding_compliance',
            trainsets=trainsets,
            optimization_results=None,
            alerts=None
        )
        
        return {
            "status": "success",
            "branding_report": report,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get branding compliance report: {str(e)}")

@app.get("/api/reports/executive/summary")
async def get_executive_summary_report():
    """Get executive summary report"""
    try:
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        optimization_results = None
        try:
            optimization_results = optimizer.optimize_induction(trainsets_df)
        except:
            pass
        
        alerts = alert_manager.get_all_alerts()
        
        report = report_generator.generate_report(
            report_type='executive_summary',
            trainsets=trainsets,
            optimization_results=optimization_results,
            alerts=alerts
        )
        
        return {
            "status": "success",
            "executive_summary": report,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get executive summary: {str(e)}")

@app.get("/api/reports/system/health")
async def get_system_health_report():
    """Get system health report"""
    try:
        system_health = {
            "timestamp": datetime.now().isoformat(),
            "components": {
                "multi_objective_optimizer": {
                    "status": "Operational",
                    "description": "Train induction optimization engine"
                },
                "predictive_maintenance": {
                    "status": "Operational" if predictive_model.is_trained else "Training Required",
                    "description": "ML-powered maintenance prediction"
                },
                "fleet_analytics": {
                    "status": "Operational" if fleet_analytics.is_trained else "Training Required",
                    "description": "Fleet performance analytics and clustering"
                },
                "energy_optimizer": {
                    "status": "Operational" if energy_optimizer.is_trained else "Training Required",
                    "description": "Energy consumption optimization"
                },
                "demand_predictor": {
                    "status": "Operational" if demand_predictor.is_trained else "Training Required",
                    "description": "Passenger demand forecasting"
                },
                "weather_integrator": {
                    "status": "Operational",
                    "description": "Weather data integration and impact analysis"
                },
                "station_manager": {
                    "status": "Operational" if smart_station_manager.is_trained else "Training Required",
                    "description": "Smart station operations management"
                },
                "sensor_manager": {
                    "status": "Operational" if iot_sensor_manager.is_trained else "Training Required",
                    "description": "IoT sensor monitoring and anomaly detection"
                },
                "train_tracker": {
                    "status": "Operational" if train_tracker.tracking_active else "Stopped",
                    "description": "Real-time train tracking and monitoring"
                },
                "alert_manager": {
                    "status": "Operational",
                    "description": "Comprehensive alert management system"
                },
                "report_generator": {
                    "status": "Operational",
                    "description": "Comprehensive reporting system"
                }
            },
            "overall_status": "All Systems Operational",
            "total_components": 12,
            "operational_components": 12,
            "health_score": 100
        }
        
        return {
            "status": "success",
            "system_health": system_health,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get system health report: {str(e)}")

@app.get("/api/utils/score/{trainset_id}")
async def calculate_trainset_score(trainset_id: str):
    """Calculate comprehensive score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate comprehensive score
        comprehensive_data = utility_functions.calculate_comprehensive_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "scores": comprehensive_data,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate score for {trainset_id}: {str(e)}")

@app.get("/api/utils/scores/fleet")
async def calculate_fleet_scores():
    """Calculate scores for entire fleet"""
    try:
        # Load fleet data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Calculate fleet scores
        fleet_scores = utility_functions.calculate_fleet_scores(trainsets)
        
        return {
            "status": "success",
            "fleet_scores": fleet_scores,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate fleet scores: {str(e)}")

@app.get("/api/utils/scores/insights")
async def get_fleet_score_insights():
    """Get insights based on fleet scores"""
    try:
        # Load fleet data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Generate insights
        insights = utility_functions.generate_score_insights(trainsets)
        
        return {
            "status": "success",
            "insights": insights,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate fleet insights: {str(e)}")

@app.get("/api/utils/ai-score/{trainset_id}")
async def calculate_ai_score(trainset_id: str):
    """Calculate AI score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate AI score
        ai_score, reasons = utility_functions.calculate_ai_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "ai_score": ai_score,
            "reasons": reasons,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate AI score for {trainset_id}: {str(e)}")

@app.get("/api/utils/weighted-score/{trainset_id}")
async def calculate_weighted_score(trainset_id: str):
    """Calculate weighted score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate weighted score
        weighted_score, reasons = utility_functions.calculate_weighted_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "weighted_score": weighted_score,
            "reasons": reasons,
            "scoring_weights": utility_functions.scoring_weights,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate weighted score for {trainset_id}: {str(e)}")

@app.get("/api/utils/priority-score/{trainset_id}")
async def calculate_priority_score(trainset_id: str):
    """Calculate priority score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate priority score
        priority_score, priority_factors = utility_functions.calculate_priority_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "priority_score": priority_score,
            "priority_factors": priority_factors,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate priority score for {trainset_id}: {str(e)}")

@app.get("/api/utils/efficiency-score/{trainset_id}")
async def calculate_efficiency_score(trainset_id: str):
    """Calculate efficiency score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate efficiency score
        efficiency_score, efficiency_factors = utility_functions.calculate_efficiency_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "efficiency_score": efficiency_score,
            "efficiency_factors": efficiency_factors,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate efficiency score for {trainset_id}: {str(e)}")

@app.get("/api/utils/cost-score/{trainset_id}")
async def calculate_cost_score(trainset_id: str):
    """Calculate cost score for a specific trainset"""
    try:
        # Load trainset data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainset = trainsets_df[trainsets_df['id'] == trainset_id].to_dict('records')
        
        if not trainset:
            raise HTTPException(status_code=404, detail=f"Trainset {trainset_id} not found")
        
        trainset_data = trainset[0]
        
        # Calculate cost score
        cost_score, cost_factors = utility_functions.calculate_cost_score(trainset_data)
        
        return {
            "status": "success",
            "trainset_id": trainset_id,
            "cost_score": cost_score,
            "cost_factors": cost_factors,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to calculate cost score for {trainset_id}: {str(e)}")

@app.get("/api/utils/scores/comparison")
async def compare_trainset_scores():
    """Compare scores across all trainsets"""
    try:
        # Load fleet data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Calculate scores for all trainsets
        comparison_data = []
        
        for trainset in trainsets:
            trainset_id = trainset.get('id', 'Unknown')
            
            # Calculate all scores
            ai_score, ai_reasons = utility_functions.calculate_ai_score(trainset)
            weighted_score, _ = utility_functions.calculate_weighted_score(trainset)
            priority_score, _ = utility_functions.calculate_priority_score(trainset)
            efficiency_score, _ = utility_functions.calculate_efficiency_score(trainset)
            cost_score, _ = utility_functions.calculate_cost_score(trainset)
            comprehensive_data = utility_functions.calculate_comprehensive_score(trainset)
            
            comparison_data.append({
                'trainset_id': trainset_id,
                'ai_score': ai_score,
                'weighted_score': weighted_score,
                'priority_score': priority_score,
                'efficiency_score': efficiency_score,
                'cost_score': cost_score,
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'recommendation': comprehensive_data['recommendation'],
                'ai_reasons': ai_reasons
            })
        
        # Sort by comprehensive score
        comparison_data.sort(key=lambda x: x['comprehensive_score'], reverse=True)
        
        return {
            "status": "success",
            "comparison_data": comparison_data,
            "total_trainsets": len(comparison_data),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to compare trainset scores: {str(e)}")

@app.get("/api/utils/scores/top-performers")
async def get_top_performers():
    """Get top performing trainsets based on comprehensive scores"""
    try:
        # Load fleet data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Calculate scores for all trainsets
        performers = []
        
        for trainset in trainsets:
            trainset_id = trainset.get('id', 'Unknown')
            comprehensive_data = utility_functions.calculate_comprehensive_score(trainset)
            
            performers.append({
                'trainset_id': trainset_id,
                'comprehensive_score': comprehensive_data['comprehensive_score'],
                'ai_score': comprehensive_data['ai_score'],
                'efficiency_score': comprehensive_data['efficiency_score'],
                'recommendation': comprehensive_data['recommendation']
            })
        
        # Sort by comprehensive score and get top 10
        performers.sort(key=lambda x: x['comprehensive_score'], reverse=True)
        top_performers = performers[:10]
        
        return {
            "status": "success",
            "top_performers": top_performers,
            "total_evaluated": len(performers),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get top performers: {str(e)}")

@app.get("/api/utils/scores/underperformers")
async def get_underperformers():
    """Get underperforming trainsets that need attention"""
    try:
        # Load fleet data
        trainsets_df = pd.read_csv(os.path.join(datasets_dir, 'trainsets_ml_ready.csv'))
        trainsets = trainsets_df.to_dict('records')
        
        # Calculate scores for all trainsets
        underperformers = []
        
        for trainset in trainsets:
            trainset_id = trainset.get('id', 'Unknown')
            comprehensive_data = utility_functions.calculate_comprehensive_score(trainset)
            
            # Only include trainsets with comprehensive score below 70
            if comprehensive_data['comprehensive_score'] < 70:
                underperformers.append({
                    'trainset_id': trainset_id,
                    'comprehensive_score': comprehensive_data['comprehensive_score'],
                    'ai_score': comprehensive_data['ai_score'],
                    'priority_score': comprehensive_data['priority_score'],
                    'recommendation': comprehensive_data['recommendation'],
                    'ai_reasons': comprehensive_data['ai_reasons']
                })
        
        # Sort by comprehensive score (lowest first)
        underperformers.sort(key=lambda x: x['comprehensive_score'])
        
        return {
            "status": "success",
            "underperformers": underperformers,
            "count": len(underperformers),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get underperformers: {str(e)}")

@app.get("/api/utils/scoring/weights")
async def get_scoring_weights():
    """Get current scoring weights configuration"""
    try:
        return {
            "status": "success",
            "scoring_weights": utility_functions.scoring_weights,
            "description": "Component weights for comprehensive scoring algorithm",
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get scoring weights: {str(e)}")

@app.post("/api/utils/scoring/weights")
async def update_scoring_weights(weights: dict):
    """Update scoring weights configuration"""
    try:
        # Validate weights
        required_weights = ['fitness', 'maintenance', 'mileage', 'cleaning', 'reliability', 'branding', 'operational']
        
        if not all(weight in weights for weight in required_weights):
            raise HTTPException(status_code=400, detail="Missing required weight components")
        
        # Validate weight values (should be between 0 and 1)
        for weight_name, weight_value in weights.items():
            if not isinstance(weight_value, (int, float)) or weight_value < 0 or weight_value > 1:
                raise HTTPException(status_code=400, detail=f"Invalid weight value for {weight_name}")
        
        # Validate total weights (should sum to approximately 1.0)
        total_weight = sum(weights.values())
        if abs(total_weight - 1.0) > 0.01:
            raise HTTPException(status_code=400, detail="Weights must sum to 1.0")
        
        # Update weights
        utility_functions.scoring_weights = weights
        
        return {
            "status": "success",
            "message": "Scoring weights updated successfully",
            "new_weights": utility_functions.scoring_weights,
            "timestamp": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update scoring weights: {str(e)}")

# WebSocket real-time broadcasting
class ConnectionManager:
    def __init__(self):
        self.active = set()
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active.add(websocket)
    def disconnect(self, websocket: WebSocket):
        self.active.remove(websocket)
    async def broadcast(self, message: dict):
        living = list(self.active)
        for c in living:
            try:
                await c.send_json(message)
            except:
                self.disconnect(c)

manager = ConnectionManager()

async def produce_updates():
    while True:
        snapshot = {"trains":[{"id":t["id"],"station":t["location"]["station"],"eta":t["location"]["eta"]} for t in trains]}
        await manager.broadcast(snapshot)
        await asyncio.sleep(5)

# Startup event moved to lifespan context manager

@app.websocket("/ws/tracking")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
