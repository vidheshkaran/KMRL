"""
Optimization and ML classes for KMRL Backend
Contains MultiObjectiveOptimizer, PredictiveMaintenanceModel, and related classes
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import LabelEncoder
from sklearn.svm import SVR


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
