"""
ML Accuracy Improvement Module for KMRL AI
This module provides enhanced ML models with proper validation, cross-validation,
and improved accuracy metrics.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor, ExtraTreesRegressor
from sklearn.model_selection import train_test_split, cross_val_score, TimeSeriesSplit, GridSearchCV
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error, accuracy_score, classification_report
from sklearn.preprocessing import StandardScaler, RobustScaler, MinMaxScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
import warnings
import logging
from typing import Dict, List, Tuple, Optional, Any
import joblib
import os

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class ModelValidator:
    """Enhanced model validation with proper splits and metrics"""
    
    def __init__(self):
        self.scalers = {}
        self.baseline_models = {}
        
    def create_time_series_splits(self, data: pd.DataFrame, target_col: str, n_splits: int = 5) -> List[Tuple]:
        """Create time series aware train/test splits"""
        tscv = TimeSeriesSplit(n_splits=n_splits)
        splits = []
        
        for train_idx, test_idx in tscv.split(data):
            train_data = data.iloc[train_idx]
            test_data = data.iloc[test_idx]
            splits.append((train_data, test_data))
            
        return splits
    
    def evaluate_model_comprehensive(self, model, X_train, X_test, y_train, y_test, model_name: str) -> Dict:
        """Comprehensive model evaluation with multiple metrics"""
        # Train model
        model.fit(X_train, y_train)
        
        # Predictions
        y_train_pred = model.predict(X_train)
        y_test_pred = model.predict(X_test)
        
        # Calculate metrics
        metrics = {
            'model_name': model_name,
            'train_r2': r2_score(y_train, y_train_pred),
            'test_r2': r2_score(y_test, y_test_pred),
            'train_rmse': np.sqrt(mean_squared_error(y_train, y_train_pred)),
            'test_rmse': np.sqrt(mean_squared_error(y_test, y_test_pred)),
            'train_mae': mean_absolute_error(y_train, y_train_pred),
            'test_mae': mean_absolute_error(y_test, y_test_pred),
            'overfitting_score': r2_score(y_train, y_train_pred) - r2_score(y_test, y_test_pred),
            'model_type': type(model).__name__
        }
        
        # Cross-validation score
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='r2')
        metrics['cv_mean'] = cv_scores.mean()
        metrics['cv_std'] = cv_scores.std()
        
        return metrics
    
    def create_baseline_models(self, X_train, y_train) -> Dict:
        """Create baseline models for comparison"""
        baselines = {}
        
        # Simple linear regression
        baselines['linear'] = LinearRegression()
        baselines['ridge'] = Ridge(alpha=1.0)
        baselines['lasso'] = Lasso(alpha=0.1)
        
        # Simple ensemble
        baselines['simple_rf'] = RandomForestRegressor(n_estimators=10, random_state=42)
        
        return baselines

class EnhancedPredictiveMaintenanceModel:
    """Enhanced predictive maintenance model with improved accuracy"""
    
    def __init__(self):
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        self.is_trained = False
        self.validation_metrics = {}
        self.best_models = {}
        
    def prepare_enhanced_features(self, historical_data):
        """Enhanced feature engineering for maintenance prediction"""
        features = []
        labels = []
        cost_labels = []
        severity_labels = []
        
        for record in historical_data:
            if not isinstance(record, dict):
                continue
                
            # Basic features
            feature_vector = [
                record.get('total_mileage_km', 0),
                record.get('mileage_since_maintenance', 0),
                record.get('average_component_wear', 0),
                record.get('open_job_cards', 0),
                record.get('fitness_rolling_stock', 0),
                record.get('fitness_signalling', 0),
                record.get('fitness_telecom', 0),
                record.get('days_since_service', 0),
                record.get('reliability_score', 0)
            ]
            
            # Enhanced features
            feature_vector.extend([
                record.get('total_mileage_km', 0) / max(record.get('days_since_service', 1), 1),  # Daily mileage
                record.get('average_component_wear', 0) * record.get('open_job_cards', 0),  # Wear-job interaction
                record.get('fitness_rolling_stock', 0) + record.get('fitness_signalling', 0) + record.get('fitness_telecom', 0),  # Combined fitness
                record.get('total_mileage_km', 0) * record.get('average_component_wear', 0),  # Mileage-wear interaction
                np.sqrt(record.get('open_job_cards', 0)),  # Square root of job cards
                record.get('days_since_service', 0) ** 2,  # Quadratic days
            ])
            
            # Handle missing values
            feature_vector = [0 if np.isnan(x) or np.isinf(x) else x for x in feature_vector]
            
            features.append(feature_vector)
            
            # Labels
            maintenance_days = record.get('days_until_maintenance', 30)
            labels.append(maintenance_days)
            
            cost = record.get('predicted_cost', 1000)
            cost_labels.append(cost)
            
            severity = record.get('severity_level', 1)
            severity_labels.append(severity)
        
        return np.array(features), np.array(labels), np.array(cost_labels), np.array(severity_labels)
    
    def train_enhanced_model(self, historical_data):
        """Train enhanced predictive maintenance model with proper validation"""
        try:
            if not historical_data or len(historical_data) < 20:
                logger.warning("Insufficient data for enhanced ML training")
                self.is_trained = False
                return False
            
            features, labels, cost_labels, severity_labels = self.prepare_enhanced_features(historical_data)
            
            if len(features) < 20:
                logger.warning("Insufficient features for enhanced ML training")
                self.is_trained = False
                return False
            
            # Create DataFrame for easier handling
            feature_names = [
                'total_mileage_km', 'mileage_since_maintenance', 'average_component_wear',
                'open_job_cards', 'fitness_rolling_stock', 'fitness_signalling', 'fitness_telecom',
                'days_since_service', 'reliability_score', 'daily_mileage', 'wear_job_interaction',
                'combined_fitness', 'mileage_wear_interaction', 'sqrt_job_cards', 'quadratic_days'
            ]
            
            df = pd.DataFrame(features, columns=feature_names)
            df['maintenance_days'] = labels
            df['cost'] = cost_labels
            df['severity'] = severity_labels
            
            # Remove outliers using IQR method
            for col in feature_names:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
            
            if len(df) < 15:
                logger.warning("Too few samples after outlier removal")
                self.is_trained = False
                return False
            
            # Split data properly
            X = df[feature_names]
            y_maintenance = df['maintenance_days']
            y_cost = df['cost']
            y_severity = df['severity']
            
            # Use time series split for validation
            validator = ModelValidator()
            splits = validator.create_time_series_splits(df, 'maintenance_days', n_splits=3)
            
            best_maintenance_model = None
            best_cost_model = None
            best_severity_model = None
            best_maintenance_score = -np.inf
            best_cost_score = -np.inf
            best_severity_score = -np.inf
            
            # Test multiple model architectures
            model_configs = {
                'rf_enhanced': RandomForestRegressor(n_estimators=200, max_depth=10, min_samples_split=5, random_state=42),
                'gb_enhanced': GradientBoostingRegressor(n_estimators=200, max_depth=6, learning_rate=0.1, random_state=42),
                'et_enhanced': ExtraTreesRegressor(n_estimators=200, max_depth=10, min_samples_split=5, random_state=42),
                'mlp_enhanced': MLPRegressor(hidden_layer_sizes=(100, 50), max_iter=1000, random_state=42)
            }
            
            for split_idx, (train_data, test_data) in enumerate(splits):
                X_train = train_data[feature_names]
                X_test = test_data[feature_names]
                y_train_maintenance = train_data['maintenance_days']
                y_test_maintenance = test_data['maintenance_days']
                y_train_cost = train_data['cost']
                y_test_cost = test_data['cost']
                y_train_severity = train_data['severity']
                y_test_severity = test_data['severity']
                
                # Scale features
                scaler = RobustScaler()
                X_train_scaled = scaler.fit_transform(X_train)
                X_test_scaled = scaler.transform(X_test)
                
                # Test different models
                for model_name, model in model_configs.items():
                    # Maintenance prediction
                    maintenance_metrics = validator.evaluate_model_comprehensive(
                        model, X_train_scaled, X_test_scaled, y_train_maintenance, y_test_maintenance, f"{model_name}_maintenance"
                    )
                    
                    if maintenance_metrics['test_r2'] > best_maintenance_score:
                        best_maintenance_score = maintenance_metrics['test_r2']
                        best_maintenance_model = model
                        self.scalers['maintenance'] = scaler
                    
                    # Cost prediction
                    cost_metrics = validator.evaluate_model_comprehensive(
                        model, X_train_scaled, X_test_scaled, y_train_cost, y_test_cost, f"{model_name}_cost"
                    )
                    
                    if cost_metrics['test_r2'] > best_cost_score:
                        best_cost_score = cost_metrics['test_r2']
                        best_cost_model = model
                        self.scalers['cost'] = scaler
                    
                    # Severity classification
                    severity_model = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
                    severity_model.fit(X_train_scaled, y_train_severity)
                    y_pred_severity = severity_model.predict(X_test_scaled)
                    severity_accuracy = accuracy_score(y_test_severity, y_pred_severity)
                    
                    if severity_accuracy > best_severity_score:
                        best_severity_score = severity_accuracy
                        best_severity_model = severity_model
                        self.scalers['severity'] = scaler
            
            # Train final models on full dataset
            X_scaled = RobustScaler().fit_transform(X)
            
            self.best_models['maintenance'] = best_maintenance_model
            self.best_models['cost'] = best_cost_model
            self.best_models['severity'] = best_severity_model
            
            # Train on full dataset
            self.best_models['maintenance'].fit(X_scaled, y_maintenance)
            self.best_models['cost'].fit(X_scaled, y_cost)
            self.best_models['severity'].fit(X_scaled, y_severity)
            
            # Store feature importance
            if hasattr(self.best_models['maintenance'], 'feature_importances_'):
                self.feature_importance['maintenance'] = self.best_models['maintenance'].feature_importances_
            if hasattr(self.best_models['cost'], 'feature_importances_'):
                self.feature_importance['cost'] = self.best_models['cost'].feature_importances_
            
            self.is_trained = True
            
            # Store validation metrics
            self.validation_metrics = {
                'maintenance_r2': best_maintenance_score,
                'cost_r2': best_cost_score,
                'severity_accuracy': best_severity_score,
                'training_samples': len(df),
                'feature_count': len(feature_names)
            }
            
            logger.info(f"Enhanced ML model trained successfully with R² scores: Maintenance={best_maintenance_score:.3f}, Cost={best_cost_score:.3f}, Severity={best_severity_score:.3f}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error training enhanced model: {e}")
            self.is_trained = False
            return False
    
    def predict_maintenance(self, trainset_data):
        """Enhanced maintenance prediction"""
        if not self.is_trained:
            return self._heuristic_prediction(trainset_data)
        
        try:
            features = self.prepare_enhanced_features([trainset_data])[0][0]
            features_scaled = self.scalers['maintenance'].transform([features])
            
            maintenance_days = self.best_models['maintenance'].predict(features_scaled)[0]
            cost = self.best_models['cost'].predict(features_scaled)[0]
            severity = self.best_models['severity'].predict(features_scaled)[0]
            
            return {
                'days_until_maintenance': max(1, int(maintenance_days)),
                'predicted_cost': max(100, float(cost)),
                'severity_level': max(1, min(5, int(severity))),
                'confidence': min(0.95, max(0.6, self.validation_metrics.get('maintenance_r2', 0.7))),
                'model_type': 'Enhanced ML'
            }
            
        except Exception as e:
            logger.error(f"Error in enhanced prediction: {e}")
            return self._heuristic_prediction(trainset_data)
    
    def _heuristic_prediction(self, trainset_data):
        """Fallback heuristic prediction"""
        mileage = trainset_data.get('total_mileage_km', 0)
        wear = trainset_data.get('average_component_wear', 0)
        job_cards = trainset_data.get('open_job_cards', 0)
        
        days_until_maintenance = max(1, int(30 - (mileage / 1000) - (wear * 10) - (job_cards * 5)))
        predicted_cost = max(100, int(1000 + (mileage / 100) + (wear * 100) + (job_cards * 200)))
        severity_level = max(1, min(5, int(1 + (wear / 20) + (job_cards / 2))))
        
        return {
            'days_until_maintenance': days_until_maintenance,
            'predicted_cost': predicted_cost,
            'severity_level': severity_level,
            'confidence': 0.5,
            'model_type': 'Heuristic Fallback'
        }
    
    def get_enhanced_performance(self):
        """Get enhanced model performance metrics"""
        if not self.is_trained:
            return None
        
        return {
            'is_trained': True,
            'validation_metrics': self.validation_metrics,
            'feature_importance': self.feature_importance,
            'model_types': {
                'maintenance': type(self.best_models['maintenance']).__name__,
                'cost': type(self.best_models['cost']).__name__,
                'severity': type(self.best_models['severity']).__name__
            }
        }

class EnhancedDemandPredictor:
    """Enhanced passenger demand predictor with improved accuracy"""
    
    def __init__(self):
        self.demand_model = None
        self.peak_classifier = None
        self.scaler = None
        self.is_trained = False
        self.validation_metrics = {}
        self.feature_importance = None
        
    def prepare_enhanced_demand_features(self, demand_data):
        """Enhanced feature engineering for demand prediction"""
        features = []
        demand_labels = []
        peak_labels = []
        
        for record in demand_data:
            if not isinstance(record, dict):
                continue
            
            # Basic features
            hour = record.get('hour', 12)
            day_of_week = record.get('day_of_week', 1)
            month = record.get('month', 6)
            station_id = record.get('station_id', 1)
            passenger_count = record.get('passenger_count', 100)
            
            # Enhanced features
            feature_vector = [
                hour,
                day_of_week,
                month,
                station_id,
                np.sin(2 * np.pi * hour / 24),  # Cyclical hour
                np.cos(2 * np.pi * hour / 24),
                np.sin(2 * np.pi * day_of_week / 7),  # Cyclical day
                np.cos(2 * np.pi * day_of_week / 7),
                np.sin(2 * np.pi * month / 12),  # Cyclical month
                np.cos(2 * np.pi * month / 12),
                hour * day_of_week,  # Interaction
                hour * month,  # Interaction
                day_of_week * month,  # Interaction
                hour ** 2,  # Quadratic
                day_of_week ** 2,
                month ** 2
            ]
            
            features.append(feature_vector)
            demand_labels.append(passenger_count)
            
            # Peak hour classification (7-9 AM, 5-7 PM)
            is_peak = 1 if (7 <= hour <= 9) or (17 <= hour <= 19) else 0
            peak_labels.append(is_peak)
        
        return np.array(features), np.array(demand_labels), np.array(peak_labels)
    
    def train_enhanced_demand_model(self, demand_data):
        """Train enhanced demand prediction model"""
        try:
            if not demand_data or len(demand_data) < 50:
                logger.warning("Insufficient demand data for enhanced training")
                self.is_trained = False
                return False
            
            features, demand_labels, peak_labels = self.prepare_enhanced_demand_features(demand_data)
            
            if len(features) < 50:
                logger.warning("Insufficient features for enhanced demand training")
                self.is_trained = False
                return False
            
            # Create DataFrame
            feature_names = [
                'hour', 'day_of_week', 'month', 'station_id',
                'hour_sin', 'hour_cos', 'day_sin', 'day_cos', 'month_sin', 'month_cos',
                'hour_day_interaction', 'hour_month_interaction', 'day_month_interaction',
                'hour_squared', 'day_squared', 'month_squared'
            ]
            
            df = pd.DataFrame(features, columns=feature_names)
            df['passenger_count'] = demand_labels
            df['peak_hour'] = peak_labels
            
            # Remove outliers
            for col in feature_names:
                Q1 = df[col].quantile(0.25)
                Q3 = df[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
            
            if len(df) < 30:
                logger.warning("Too few samples after outlier removal")
                self.is_trained = False
                return False
            
            # Split data
            X = df[feature_names]
            y_demand = df['passenger_count']
            y_peak = df['peak_hour']
            
            # Time series split
            validator = ModelValidator()
            splits = validator.create_time_series_splits(df, 'passenger_count', n_splits=3)
            
            best_demand_model = None
            best_peak_model = None
            best_demand_score = -np.inf
            best_peak_score = -np.inf
            
            # Test multiple models
            demand_models = {
                'rf_enhanced': RandomForestRegressor(n_estimators=200, max_depth=12, min_samples_split=5, random_state=42),
                'gb_enhanced': GradientBoostingRegressor(n_estimators=200, max_depth=8, learning_rate=0.1, random_state=42),
                'et_enhanced': ExtraTreesRegressor(n_estimators=200, max_depth=12, min_samples_split=5, random_state=42)
            }
            
            peak_models = {
                'rf_enhanced': RandomForestClassifier(n_estimators=200, max_depth=10, min_samples_split=5, random_state=42),
                'gb_enhanced': GradientBoostingRegressor(n_estimators=200, max_depth=6, learning_rate=0.1, random_state=42),
                'et_enhanced': ExtraTreesRegressor(n_estimators=200, max_depth=10, min_samples_split=5, random_state=42)
            }
            
            for split_idx, (train_data, test_data) in enumerate(splits):
                X_train = train_data[feature_names]
                X_test = test_data[feature_names]
                y_train_demand = train_data['passenger_count']
                y_test_demand = test_data['passenger_count']
                y_train_peak = train_data['peak_hour']
                y_test_peak = test_data['peak_hour']
                
                # Scale features
                scaler = RobustScaler()
                X_train_scaled = scaler.fit_transform(X_train)
                X_test_scaled = scaler.transform(X_test)
                
                # Test demand models
                for model_name, model in demand_models.items():
                    demand_metrics = validator.evaluate_model_comprehensive(
                        model, X_train_scaled, X_test_scaled, y_train_demand, y_test_demand, f"{model_name}_demand"
                    )
                    
                    if demand_metrics['test_r2'] > best_demand_score:
                        best_demand_score = demand_metrics['test_r2']
                        best_demand_model = model
                        self.scaler = scaler
                
                # Test peak models
                for model_name, model in peak_models.items():
                    peak_model = RandomForestClassifier(n_estimators=100, max_depth=8, random_state=42)
                    peak_model.fit(X_train_scaled, y_train_peak)
                    y_pred_peak = peak_model.predict(X_test_scaled)
                    peak_accuracy = accuracy_score(y_test_peak, y_pred_peak)
                    
                    if peak_accuracy > best_peak_score:
                        best_peak_score = peak_accuracy
                        best_peak_model = peak_model
            
            # Train final models
            X_scaled = RobustScaler().fit_transform(X)
            
            self.demand_model = best_demand_model
            self.peak_classifier = best_peak_model
            
            self.demand_model.fit(X_scaled, y_demand)
            self.peak_classifier.fit(X_scaled, y_peak)
            
            # Store feature importance
            if hasattr(self.demand_model, 'feature_importances_'):
                self.feature_importance = self.demand_model.feature_importances_
            
            self.is_trained = True
            
            # Store validation metrics
            self.validation_metrics = {
                'demand_r2': best_demand_score,
                'peak_accuracy': best_peak_score,
                'training_samples': len(df),
                'feature_count': len(feature_names)
            }
            
            logger.info(f"Enhanced demand model trained successfully with R²={best_demand_score:.3f}, Peak Accuracy={best_peak_score:.3f}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error training enhanced demand model: {e}")
            self.is_trained = False
            return False
    
    def get_enhanced_performance(self):
        """Get enhanced demand model performance"""
        if not self.is_trained:
            return None
        
        return {
            'is_trained': True,
            'validation_metrics': self.validation_metrics,
            'feature_importance': self.feature_importance.tolist() if self.feature_importance is not None else None,
            'model_types': {
                'demand': type(self.demand_model).__name__,
                'peak': type(self.peak_classifier).__name__
            }
        }

class ModelAccuracyMonitor:
    """Monitor and track model accuracy over time"""
    
    def __init__(self):
        self.performance_history = {}
        self.baseline_scores = {}
        
    def log_performance(self, model_name: str, metrics: Dict):
        """Log model performance metrics"""
        if model_name not in self.performance_history:
            self.performance_history[model_name] = []
        
        self.performance_history[model_name].append({
            'timestamp': datetime.now().isoformat(),
            'metrics': metrics
        })
    
    def get_performance_trend(self, model_name: str) -> Dict:
        """Get performance trend for a model"""
        if model_name not in self.performance_history:
            return {'trend': 'no_data', 'scores': []}
        
        history = self.performance_history[model_name]
        scores = [entry['metrics'].get('test_r2', 0) for entry in history]
        
        if len(scores) < 2:
            return {'trend': 'insufficient_data', 'scores': scores}
        
        # Calculate trend
        recent_avg = np.mean(scores[-3:]) if len(scores) >= 3 else scores[-1]
        older_avg = np.mean(scores[:-3]) if len(scores) > 3 else scores[0]
        
        if recent_avg > older_avg + 0.05:
            trend = 'improving'
        elif recent_avg < older_avg - 0.05:
            trend = 'declining'
        else:
            trend = 'stable'
        
        return {
            'trend': trend,
            'scores': scores,
            'recent_avg': recent_avg,
            'older_avg': older_avg
        }
    
    def recommend_retraining(self, model_name: str) -> bool:
        """Recommend if model needs retraining"""
        trend = self.get_performance_trend(model_name)
        
        if trend['trend'] == 'declining' and trend['recent_avg'] < 0.7:
            return True
        
        return False
