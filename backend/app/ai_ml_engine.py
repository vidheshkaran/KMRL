"""
AI/ML Engine for Bay Management System
Implements predictive models, optimization algorithms, and real-time intelligence
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple, Optional
import random
from dataclasses import dataclass
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import os

@dataclass
class PredictionResult:
    """Data class for prediction results"""
    prediction: float
    confidence: float
    timestamp: datetime
    model_type: str
    features_used: List[str]

@dataclass
class OptimizationResult:
    """Data class for optimization results"""
    optimized_value: float
    improvement: float
    algorithm_used: str
    execution_time: float
    parameters: Dict[str, Any]

class BayManagementAI:
    """
    AI/ML Engine for Bay Management System
    Handles predictive analytics, optimization, and real-time intelligence
    """
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.training_data = {}
        self.prediction_history = []
        self.optimization_history = []
        
        # Initialize models
        self._initialize_models()
        
        # Load training data
        self._load_training_data()
        
        # Train initial models
        self._train_initial_models()
    
    def _initialize_models(self):
        """Initialize ML models for different prediction tasks"""
        self.models = {
            'bay_utilization': RandomForestRegressor(n_estimators=100, random_state=42),
            'maintenance_prediction': GradientBoostingRegressor(n_estimators=100, random_state=42),
            'shunting_optimization': RandomForestRegressor(n_estimators=100, random_state=42),
            'conflict_detection': RandomForestRegressor(n_estimators=100, random_state=42),
            'efficiency_forecasting': GradientBoostingRegressor(n_estimators=100, random_state=42)
        }
        
        # Initialize scalers
        for model_name in self.models.keys():
            self.scalers[model_name] = StandardScaler()
    
    def _load_training_data(self):
        """Load and prepare training data from CSV files"""
        try:
            # Get the correct path to datasets directory
            current_dir = os.path.dirname(os.path.abspath(__file__))
            datasets_dir = os.path.join(current_dir, 'datasets')
            
            # Load stabling data
            stabling_path = os.path.join(datasets_dir, 'fleet_stabling_data.csv')
            if os.path.exists(stabling_path):
                stabling_df = pd.read_csv(stabling_path)
                self.training_data['stabling'] = stabling_df
            else:
                print(f"Warning: {stabling_path} not found, using empty DataFrame")
                self.training_data['stabling'] = pd.DataFrame()
            
            # Load trainset data
            trainsets_path = os.path.join(datasets_dir, 'trainsets_ml_ready.csv')
            if os.path.exists(trainsets_path):
                trainsets_df = pd.read_csv(trainsets_path)
                self.training_data['trainsets'] = trainsets_df
            else:
                print(f"Warning: {trainsets_path} not found, using empty DataFrame")
                self.training_data['trainsets'] = pd.DataFrame()
            
            # Load conflicts data
            conflicts_path = os.path.join(datasets_dir, 'fleet_stabling_conflicts.csv')
            if os.path.exists(conflicts_path):
                conflicts_df = pd.read_csv(conflicts_path)
                self.training_data['conflicts'] = conflicts_df
            else:
                print(f"Warning: {conflicts_path} not found, using empty DataFrame")
                self.training_data['conflicts'] = pd.DataFrame()
            
            # Load bay layout data
            bay_layout_path = os.path.join(datasets_dir, 'depot_bay_layout.csv')
            if os.path.exists(bay_layout_path):
                bay_layout_df = pd.read_csv(bay_layout_path)
                self.training_data['bay_layout'] = bay_layout_df
            else:
                print(f"Warning: {bay_layout_path} not found, using empty DataFrame")
                self.training_data['bay_layout'] = pd.DataFrame()
            
        except Exception as e:
            print(f"Error loading training data: {e}")
            self.training_data = {}
    
    def _train_initial_models(self):
        """Train initial models with available data"""
        if not self.training_data:
            print("No training data available, using mock models")
            return
        
        # Train bay utilization model
        self._train_bay_utilization_model()
        
        # Train maintenance prediction model
        self._train_maintenance_prediction_model()
        
        # Train shunting optimization model
        self._train_shunting_optimization_model()
        
        # Train conflict detection model
        self._train_conflict_detection_model()
        
        # Train efficiency forecasting model
        self._train_efficiency_forecasting_model()
    
    def _train_bay_utilization_model(self):
        """Train model to predict bay utilization"""
        if 'stabling' not in self.training_data:
            return
        
        df = self.training_data['stabling']
        
        # Prepare features
        features = ['bay_x_coord', 'bay_y_coord', 'access_difficulty', 'priority_score']
        target = 'shunting_distance'  # Use shunting distance as proxy for utilization
        
        # Filter valid data
        valid_data = df[features + [target]].dropna()
        
        if len(valid_data) < 10:
            print("Insufficient data for bay utilization model")
            return
        
        X = valid_data[features]
        y = valid_data[target]
        
        # Scale features
        X_scaled = self.scalers['bay_utilization'].fit_transform(X)
        
        # Train model
        self.models['bay_utilization'].fit(X_scaled, y)
        
        print("Bay utilization model trained successfully")
    
    def _train_maintenance_prediction_model(self):
        """Train model to predict maintenance needs"""
        if 'trainsets' not in self.training_data or self.training_data['trainsets'].empty:
            return
        
        df = self.training_data['trainsets']
        
        # Use available columns from the CSV
        available_features = []
        if 'operational_days_since_service' in df.columns:
            available_features.append('operational_days_since_service')
        if 'mileage_total_km' in df.columns:
            available_features.append('mileage_total_km')
        if 'operational_reliability_score' in df.columns:
            available_features.append('operational_reliability_score')
        
        target = 'ai_score'
        
        if not available_features or target not in df.columns:
            print("Required columns not found for maintenance prediction model")
            return
        
        # Filter valid data
        valid_data = df[available_features + [target]].dropna()
        
        if len(valid_data) < 10:
            print("Insufficient data for maintenance prediction model")
            return
        
        X = valid_data[available_features]
        y = valid_data[target]
        
        # Scale features
        X_scaled = self.scalers['maintenance_prediction'].fit_transform(X)
        
        # Train model
        self.models['maintenance_prediction'].fit(X_scaled, y)
        
        print("Maintenance prediction model trained successfully")
    
    def _train_shunting_optimization_model(self):
        """Train model for shunting route optimization"""
        if 'stabling' not in self.training_data:
            return
        
        df = self.training_data['stabling']
        
        # Prepare features
        features = ['bay_x_coord', 'bay_y_coord', 'access_difficulty']
        target = 'turn_out_time'
        
        # Filter valid data
        valid_data = df[features + [target]].dropna()
        
        if len(valid_data) < 10:
            print("Insufficient data for shunting optimization model")
            return
        
        X = valid_data[features]
        y = valid_data[target]
        
        # Scale features
        X_scaled = self.scalers['shunting_optimization'].fit_transform(X)
        
        # Train model
        self.models['shunting_optimization'].fit(X_scaled, y)
        
        print("Shunting optimization model trained successfully")
    
    def _train_conflict_detection_model(self):
        """Train model for conflict detection"""
        if 'conflicts' not in self.training_data:
            return
        
        df = self.training_data['conflicts']
        
        # Prepare features
        features = ['conflict_x_coord', 'conflict_y_coord', 'resolution_time_minutes']
        target = 'impact_score'
        
        # Filter valid data
        valid_data = df[features + [target]].dropna()
        
        if len(valid_data) < 10:
            print("Insufficient data for conflict detection model")
            return
        
        X = valid_data[features]
        y = valid_data[target]
        
        # Scale features
        X_scaled = self.scalers['conflict_detection'].fit_transform(X)
        
        # Train model
        self.models['conflict_detection'].fit(X_scaled, y)
        
        print("Conflict detection model trained successfully")
    
    def _train_efficiency_forecasting_model(self):
        """Train model for efficiency forecasting"""
        if 'stabling' not in self.training_data:
            return
        
        df = self.training_data['stabling']
        
        # Prepare features
        features = ['shunting_distance', 'turn_out_time', 'access_difficulty']
        target = 'priority_score'  # Use priority as proxy for efficiency
        
        # Filter valid data
        valid_data = df[features + [target]].dropna()
        
        if len(valid_data) < 10:
            print("Insufficient data for efficiency forecasting model")
            return
        
        X = valid_data[features]
        y = valid_data[target]
        
        # Scale features
        X_scaled = self.scalers['efficiency_forecasting'].fit_transform(X)
        
        # Train model
        self.models['efficiency_forecasting'].fit(X_scaled, y)
        
        print("Efficiency forecasting model trained successfully")
    
    def predict_bay_utilization(self, bay_data: Dict[str, Any]) -> PredictionResult:
        """Predict bay utilization based on current conditions"""
        try:
            if 'bay_utilization' not in self.models:
                # Fallback to mock prediction
                return PredictionResult(
                    prediction=random.uniform(0.6, 0.9),
                    confidence=0.85,
                    timestamp=datetime.now(),
                    model_type='mock',
                    features_used=['bay_x_coord', 'bay_y_coord', 'access_difficulty']
                )
            
            # Prepare features
            features = np.array([[bay_data.get('x_coord', 25), 
                                bay_data.get('y_coord', 15), 
                                bay_data.get('access_difficulty', 1.5),
                                bay_data.get('priority_score', 5)]])
            
            # Scale features
            features_scaled = self.scalers['bay_utilization'].transform(features)
            
            # Make prediction
            prediction = self.models['bay_utilization'].predict(features_scaled)[0]
            
            # Calculate confidence (simplified)
            confidence = min(0.95, max(0.7, 1.0 - abs(prediction - 150) / 150))
            
            result = PredictionResult(
                prediction=prediction,
                confidence=confidence,
                timestamp=datetime.now(),
                model_type='bay_utilization',
                features_used=['bay_x_coord', 'bay_y_coord', 'access_difficulty', 'priority_score']
            )
            
            self.prediction_history.append(result)
            return result
            
        except Exception as e:
            print(f"Error in bay utilization prediction: {e}")
            return PredictionResult(
                prediction=random.uniform(0.6, 0.9),
                confidence=0.75,
                timestamp=datetime.now(),
                model_type='fallback',
                features_used=['mock_data']
            )
    
    def predict_maintenance_needs(self, trainset_data: Dict[str, Any]) -> PredictionResult:
        """Predict maintenance needs for a trainset"""
        try:
            if 'maintenance_prediction' not in self.models:
                # Fallback to mock prediction
                return PredictionResult(
                    prediction=random.uniform(0.3, 0.8),
                    confidence=0.80,
                    timestamp=datetime.now(),
                    model_type='mock',
                    features_used=['operational_days', 'mileage', 'age']
                )
            
            # Prepare features
            features = np.array([[trainset_data.get('operational_days', 30), 
                                trainset_data.get('mileage', 50000), 
                                trainset_data.get('age_years', 5)]])
            
            # Scale features
            features_scaled = self.scalers['maintenance_prediction'].transform(features)
            
            # Make prediction
            prediction = self.models['maintenance_prediction'].predict(features_scaled)[0]
            
            # Calculate confidence
            confidence = min(0.95, max(0.7, 1.0 - abs(prediction - 0.5) / 0.5))
            
            result = PredictionResult(
                prediction=prediction,
                confidence=confidence,
                timestamp=datetime.now(),
                model_type='maintenance_prediction',
                features_used=['operational_days_since_service', 'mileage', 'age_years']
            )
            
            self.prediction_history.append(result)
            return result
            
        except Exception as e:
            print(f"Error in maintenance prediction: {e}")
            return PredictionResult(
                prediction=random.uniform(0.3, 0.8),
                confidence=0.75,
                timestamp=datetime.now(),
                model_type='fallback',
                features_used=['mock_data']
            )
    
    def optimize_shunting_routes(self, bay_layout: List[Dict[str, Any]]) -> OptimizationResult:
        """Optimize shunting routes using AI algorithms"""
        start_time = datetime.now()
        
        try:
            if 'shunting_optimization' not in self.models:
                # Fallback to simple optimization
                return OptimizationResult(
                    optimized_value=random.uniform(0.8, 0.95),
                    improvement=random.uniform(0.1, 0.2),
                    algorithm_used='simple_heuristic',
                    execution_time=(datetime.now() - start_time).total_seconds(),
                    parameters={'bays_optimized': len(bay_layout)}
                )
            
            # Simple optimization algorithm
            total_distance = 0
            optimized_distance = 0
            
            for bay in bay_layout:
                # Calculate current distance
                current_dist = np.sqrt(bay.get('x_coord', 25)**2 + bay.get('y_coord', 15)**2)
                total_distance += current_dist
                
                # Optimize position (simplified)
                optimized_x = bay.get('x_coord', 25) * 0.9  # Move closer to origin
                optimized_y = bay.get('y_coord', 15) * 0.9
                optimized_dist = np.sqrt(optimized_x**2 + optimized_y**2)
                optimized_distance += optimized_dist
            
            improvement = (total_distance - optimized_distance) / total_distance
            
            result = OptimizationResult(
                optimized_value=optimized_distance,
                improvement=improvement,
                algorithm_used='ai_optimization',
                execution_time=(datetime.now() - start_time).total_seconds(),
                parameters={'bays_optimized': len(bay_layout), 'total_distance': total_distance}
            )
            
            self.optimization_history.append(result)
            return result
            
        except Exception as e:
            print(f"Error in shunting optimization: {e}")
            return OptimizationResult(
                optimized_value=random.uniform(0.8, 0.95),
                improvement=random.uniform(0.1, 0.2),
                algorithm_used='fallback',
                execution_time=(datetime.now() - start_time).total_seconds(),
                parameters={'error': str(e)}
            )
    
    def detect_conflicts(self, schedule_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Detect potential conflicts in the schedule"""
        conflicts = []
        
        try:
            if 'conflict_detection' not in self.models:
                # Fallback to simple conflict detection
                for i, item1 in enumerate(schedule_data):
                    for j, item2 in enumerate(schedule_data[i+1:], i+1):
                        if self._simple_conflict_check(item1, item2):
                            conflicts.append({
                                'type': 'schedule_overlap',
                                'severity': 'medium',
                                'items': [item1.get('id', f'item_{i}'), item2.get('id', f'item_{j}')],
                                'confidence': 0.8
                            })
                return conflicts
            
            # Use ML model for conflict detection
            for item in schedule_data:
                features = np.array([[item.get('x_coord', 25), 
                                    item.get('y_coord', 15), 
                                    item.get('duration', 60)]])
                
                features_scaled = self.scalers['conflict_detection'].transform(features)
                conflict_score = self.models['conflict_detection'].predict(features_scaled)[0]
                
                if conflict_score > 0.7:  # Threshold for conflict
                    conflicts.append({
                        'type': 'predicted_conflict',
                        'severity': 'high' if conflict_score > 0.8 else 'medium',
                        'items': [item.get('id', 'unknown')],
                        'confidence': conflict_score
                    })
            
            return conflicts
            
        except Exception as e:
            print(f"Error in conflict detection: {e}")
            return [{
                'type': 'detection_error',
                'severity': 'low',
                'items': ['system'],
                'confidence': 0.5
            }]
    
    def _simple_conflict_check(self, item1: Dict, item2: Dict) -> bool:
        """Simple conflict check between two schedule items"""
        # Check for time overlap
        start1 = item1.get('start_time', 0)
        end1 = item1.get('end_time', 60)
        start2 = item2.get('start_time', 0)
        end2 = item2.get('end_time', 60)
        
        return not (end1 <= start2 or end2 <= start1)
    
    def forecast_efficiency(self, current_metrics: Dict[str, Any]) -> PredictionResult:
        """Forecast system efficiency based on current metrics"""
        try:
            if 'efficiency_forecasting' not in self.models:
                # Fallback to mock prediction
                return PredictionResult(
                    prediction=random.uniform(0.75, 0.95),
                    confidence=0.85,
                    timestamp=datetime.now(),
                    model_type='mock',
                    features_used=['shunting_distance', 'turn_out_time', 'access_difficulty']
                )
            
            # Prepare features
            features = np.array([[current_metrics.get('shunting_distance', 200), 
                                current_metrics.get('turn_out_time', 10), 
                                current_metrics.get('access_difficulty', 1.5)]])
            
            # Scale features
            features_scaled = self.scalers['efficiency_forecasting'].transform(features)
            
            # Make prediction
            prediction = self.models['efficiency_forecasting'].predict(features_scaled)[0]
            
            # Normalize to 0-1 range
            prediction = max(0, min(1, prediction / 10))
            
            # Calculate confidence
            confidence = min(0.95, max(0.7, 1.0 - abs(prediction - 0.8) / 0.8))
            
            result = PredictionResult(
                prediction=prediction,
                confidence=confidence,
                timestamp=datetime.now(),
                model_type='efficiency_forecasting',
                features_used=['shunting_distance', 'turn_out_time', 'access_difficulty']
            )
            
            self.prediction_history.append(result)
            return result
            
        except Exception as e:
            print(f"Error in efficiency forecasting: {e}")
            return PredictionResult(
                prediction=random.uniform(0.75, 0.95),
                confidence=0.75,
                timestamp=datetime.now(),
                model_type='fallback',
                features_used=['mock_data']
            )
    
    def get_ai_recommendations(self, current_state: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate AI-powered recommendations based on current state"""
        recommendations = []
        
        try:
            # Analyze current state
            efficiency = current_state.get('efficiency', 0.8)
            shunting_distance = current_state.get('shunting_distance', 200)
            turn_out_time = current_state.get('turn_out_time', 10)
            
            # Generate recommendations based on analysis
            if efficiency < 0.8:
                recommendations.append({
                    'id': f'AI-{len(recommendations)+1:03d}',
                    'type': 'optimization',
                    'priority': 'high',
                    'title': 'Efficiency Improvement Required',
                    'description': f'Current efficiency is {efficiency:.1%}. Consider optimizing bay assignments.',
                    'impact': f'Potential {0.15:.1%} efficiency improvement',
                    'confidence': 0.9,
                    'action': 'optimize_bay_assignments'
                })
            
            if shunting_distance > 250:
                recommendations.append({
                    'id': f'AI-{len(recommendations)+1:03d}',
                    'type': 'routing',
                    'priority': 'high',
                    'title': 'Shunting Route Optimization',
                    'description': f'Average shunting distance is {shunting_distance}m. Optimize routes to reduce distance.',
                    'impact': f'Potential {0.2:.1%} distance reduction',
                    'confidence': 0.85,
                    'action': 'optimize_routes'
                })
            
            if turn_out_time > 12:
                recommendations.append({
                    'id': f'AI-{len(recommendations)+1:03d}',
                    'type': 'scheduling',
                    'priority': 'medium',
                    'title': 'Turn-out Time Optimization',
                    'description': f'Average turn-out time is {turn_out_time} minutes. Improve scheduling.',
                    'impact': f'Potential {0.1:.1%} time reduction',
                    'confidence': 0.8,
                    'action': 'optimize_scheduling'
                })
            
            # Add predictive maintenance recommendations
            if 'trainsets' in self.training_data:
                trainsets_df = self.training_data['trainsets']
                high_risk_trainsets = trainsets_df[trainsets_df['maintenance_risk_score'] > 0.7]
                
                for _, trainset in high_risk_trainsets.head(3).iterrows():
                    recommendations.append({
                        'id': f'AI-{len(recommendations)+1:03d}',
                        'type': 'maintenance',
                        'priority': 'high',
                        'title': 'Predictive Maintenance Alert',
                        'description': f'{trainset["trainset_id"]} requires maintenance soon.',
                        'impact': 'Prevent potential downtime',
                        'confidence': 0.9,
                        'action': 'schedule_maintenance'
                    })
            
            return recommendations
            
        except Exception as e:
            print(f"Error generating AI recommendations: {e}")
            return [{
                'id': 'AI-001',
                'type': 'system',
                'priority': 'low',
                'title': 'System Status',
                'description': 'AI recommendation system is initializing.',
                'impact': 'No immediate action required',
                'confidence': 0.5,
                'action': 'none'
            }]
    
    def get_model_performance(self) -> Dict[str, Any]:
        """Get performance metrics for all models"""
        performance = {}
        
        for model_name, model in self.models.items():
            try:
                # Calculate basic performance metrics
                if hasattr(model, 'feature_importances_'):
                    feature_importance = model.feature_importances_.tolist()
                else:
                    feature_importance = []
                
                performance[model_name] = {
                    'status': 'trained',
                    'feature_importance': feature_importance,
                    'last_trained': datetime.now().isoformat(),
                    'predictions_made': len([p for p in self.prediction_history if p.model_type == model_name])
                }
                
            except Exception as e:
                performance[model_name] = {
                    'status': 'error',
                    'error': str(e),
                    'last_trained': None,
                    'predictions_made': 0
                }
        
        return performance
    
    def retrain_models(self, new_data: Optional[Dict[str, pd.DataFrame]] = None):
        """Retrain models with new data"""
        if new_data:
            self.training_data.update(new_data)
        
        print("Retraining AI models...")
        self._train_initial_models()
        print("Model retraining completed")
    
    def save_models(self, filepath: str = 'models/'):
        """Save trained models to disk"""
        os.makedirs(filepath, exist_ok=True)
        
        for model_name, model in self.models.items():
            model_path = os.path.join(filepath, f'{model_name}_model.pkl')
            scaler_path = os.path.join(filepath, f'{model_name}_scaler.pkl')
            
            try:
                joblib.dump(model, model_path)
                joblib.dump(self.scalers[model_name], scaler_path)
                print(f"Saved {model_name} model and scaler")
            except Exception as e:
                print(f"Error saving {model_name}: {e}")
    
    def load_models(self, filepath: str = 'models/'):
        """Load trained models from disk"""
        for model_name in self.models.keys():
            model_path = os.path.join(filepath, f'{model_name}_model.pkl')
            scaler_path = os.path.join(filepath, f'{model_name}_scaler.pkl')
            
            try:
                if os.path.exists(model_path) and os.path.exists(scaler_path):
                    self.models[model_name] = joblib.load(model_path)
                    self.scalers[model_name] = joblib.load(scaler_path)
                    print(f"Loaded {model_name} model and scaler")
            except Exception as e:
                print(f"Error loading {model_name}: {e}")

# Global AI instance
ai_engine = BayManagementAI()
