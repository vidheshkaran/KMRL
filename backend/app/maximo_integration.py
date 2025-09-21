"""
IBM Maximo Integration Module
Comprehensive asset management and maintenance integration for KMRL metro operations
"""

import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
import json


class MaximoIntegration:
    """
    IBM Maximo integration for comprehensive asset management
    Handles work orders, asset tracking, maintenance scheduling, and predictive analytics
    """
    
    def __init__(self):
        self.maximo_api_key = None
        self.maximo_base_url = "https://maximo-api.example.com"  # Replace with actual Maximo URL
        self.assets = {}
        self.work_orders = {}
        self.maintenance_schedules = {}
        self.asset_performance_data = {}
        self.predictive_model = None
        self.is_trained = False
        self.maintenance_cost_model = None
        self.asset_lifecycle_model = None
        
        # Initialize mock data for demonstration
        self._initialize_mock_data()
    
    def _initialize_mock_data(self):
        """Initialize mock data for demonstration purposes"""
        # Initialize assets
        asset_types = ['Train', 'Station', 'Signal', 'Power System', 'Track', 'Platform']
        asset_statuses = ['Operational', 'Under Maintenance', 'Critical', 'Retired']
        
        for i in range(1, 51):  # 50 assets
            asset_id = f"ASSET-{i:03d}"
            asset_type = random.choice(asset_types)
            
            self.assets[asset_id] = {
                'id': asset_id,
                'name': f"{asset_type} {i}",
                'type': asset_type,
                'status': random.choice(asset_statuses),
                'location': f"Location-{random.randint(1, 20)}",
                'installation_date': datetime.now() - timedelta(days=random.randint(30, 3650)),
                'last_maintenance': datetime.now() - timedelta(days=random.randint(1, 180)),
                'next_maintenance': datetime.now() + timedelta(days=random.randint(1, 90)),
                'maintenance_cost': random.uniform(1000, 50000),
                'operational_hours': random.randint(1000, 50000),
                'failure_rate': random.uniform(0.01, 0.15),
                'criticality': random.choice(['Low', 'Medium', 'High', 'Critical']),
                'vendor': random.choice(['Siemens', 'Bombardier', 'Alstom', 'Hitachi', 'Kawasaki']),
                'warranty_expiry': datetime.now() + timedelta(days=random.randint(30, 1095)),
                'energy_consumption': random.uniform(50, 500),
                'efficiency_rating': random.uniform(0.7, 0.95)
            }
        
        # Initialize work orders
        work_order_types = ['Preventive', 'Corrective', 'Emergency', 'Inspection', 'Upgrade']
        priorities = ['Low', 'Medium', 'High', 'Critical']
        
        for i in range(1, 31):  # 30 work orders
            wo_id = f"WO-{i:04d}"
            asset_id = random.choice(list(self.assets.keys()))
            
            self.work_orders[wo_id] = {
                'id': wo_id,
                'asset_id': asset_id,
                'title': f"Maintenance for {self.assets[asset_id]['name']}",
                'description': f"Detailed maintenance work for {self.assets[asset_id]['type']}",
                'type': random.choice(work_order_types),
                'priority': random.choice(priorities),
                'status': random.choice(['Open', 'In Progress', 'Completed', 'Cancelled']),
                'assigned_to': f"Technician-{random.randint(1, 10)}",
                'created_date': datetime.now() - timedelta(days=random.randint(1, 30)),
                'due_date': datetime.now() + timedelta(days=random.randint(1, 14)),
                'estimated_hours': random.uniform(2, 24),
                'actual_hours': random.uniform(1, 30) if random.random() > 0.5 else None,
                'estimated_cost': random.uniform(500, 10000),
                'actual_cost': random.uniform(400, 12000) if random.random() > 0.5 else None,
                'parts_required': random.randint(0, 10),
                'downtime_hours': random.uniform(0, 48),
                'completion_percentage': random.randint(0, 100) if random.random() > 0.3 else 0
            }
        
        # Initialize maintenance schedules
        self._generate_maintenance_schedules()
        
        # Initialize asset performance data
        self._generate_asset_performance_data()
    
    def _generate_maintenance_schedules(self):
        """Generate maintenance schedules for all assets"""
        for asset_id, asset in self.assets.items():
            schedule_id = f"SCHED-{asset_id}"
            
            # Generate maintenance intervals based on asset type
            if asset['type'] == 'Train':
                interval_days = random.randint(30, 90)
            elif asset['type'] == 'Station':
                interval_days = random.randint(60, 180)
            elif asset['type'] == 'Signal':
                interval_days = random.randint(15, 45)
            else:
                interval_days = random.randint(30, 120)
            
            self.maintenance_schedules[schedule_id] = {
                'id': schedule_id,
                'asset_id': asset_id,
                'maintenance_type': random.choice(['Preventive', 'Predictive', 'Condition-based']),
                'interval_days': interval_days,
                'last_performed': asset['last_maintenance'],
                'next_due': asset['next_maintenance'],
                'estimated_duration_hours': random.uniform(4, 16),
                'estimated_cost': random.uniform(1000, 8000),
                'required_skills': random.choice(['Electrical', 'Mechanical', 'Software', 'General']),
                'parts_inventory': random.randint(5, 50),
                'compliance_required': random.choice([True, False])
            }
    
    def _generate_asset_performance_data(self):
        """Generate performance data for assets"""
        for asset_id in self.assets.keys():
            # Generate historical performance data
            performance_data = []
            current_date = datetime.now() - timedelta(days=365)
            
            for i in range(365):  # One year of data
                current_date += timedelta(days=1)
                
                # Simulate performance metrics
                availability = random.uniform(0.85, 0.99)
                efficiency = random.uniform(0.7, 0.95)
                energy_consumption = random.uniform(50, 500)
                maintenance_cost = random.uniform(100, 2000) if random.random() < 0.1 else 0
                
                performance_data.append({
                    'date': current_date,
                    'availability': availability,
                    'efficiency': efficiency,
                    'energy_consumption': energy_consumption,
                    'maintenance_cost': maintenance_cost,
                    'downtime_hours': 24 * (1 - availability),
                    'incidents': random.randint(0, 3) if random.random() < 0.05 else 0
                })
            
            self.asset_performance_data[asset_id] = performance_data
    
    def set_maximo_credentials(self, api_key: str, base_url: str = None):
        """Set Maximo API credentials"""
        self.maximo_api_key = api_key
        if base_url:
            self.maximo_base_url = base_url
        print(f"Maximo credentials configured. Base URL: {self.maximo_base_url}")
    
    def get_asset_summary(self):
        """Get comprehensive asset summary"""
        total_assets = len(self.assets)
        operational_assets = sum(1 for a in self.assets.values() if a['status'] == 'Operational')
        maintenance_assets = sum(1 for a in self.assets.values() if a['status'] == 'Under Maintenance')
        critical_assets = sum(1 for a in self.assets.values() if a['status'] == 'Critical')
        
        # Calculate asset health score
        health_scores = []
        for asset_id, asset in self.assets.items():
            score = 100
            if asset['status'] == 'Critical':
                score -= 50
            elif asset['status'] == 'Under Maintenance':
                score -= 20
            
            # Factor in failure rate
            score -= asset['failure_rate'] * 100
            
            # Factor in operational hours (older assets score lower)
            age_factor = min(1.0, (datetime.now() - asset['installation_date']).days / 3650)
            score -= age_factor * 20
            
            health_scores.append(max(0, score))
        
        avg_health_score = sum(health_scores) / len(health_scores) if health_scores else 0
        
        return {
            'total_assets': total_assets,
            'operational_assets': operational_assets,
            'maintenance_assets': maintenance_assets,
            'critical_assets': critical_assets,
            'availability_rate': (operational_assets / total_assets * 100) if total_assets > 0 else 0,
            'average_health_score': round(avg_health_score, 1),
            'total_maintenance_cost': sum(asset['maintenance_cost'] for asset in self.assets.values()),
            'assets_by_type': self._get_assets_by_type(),
            'criticality_distribution': self._get_criticality_distribution()
        }
    
    def _get_assets_by_type(self):
        """Get asset distribution by type"""
        type_counts = {}
        for asset in self.assets.values():
            asset_type = asset['type']
            type_counts[asset_type] = type_counts.get(asset_type, 0) + 1
        return type_counts
    
    def _get_criticality_distribution(self):
        """Get asset distribution by criticality"""
        criticality_counts = {}
        for asset in self.assets.values():
            criticality = asset['criticality']
            criticality_counts[criticality] = criticality_counts.get(criticality, 0) + 1
        return criticality_counts
    
    def get_work_orders_summary(self):
        """Get work orders summary"""
        total_work_orders = len(self.work_orders)
        open_work_orders = sum(1 for wo in self.work_orders.values() if wo['status'] == 'Open')
        in_progress_work_orders = sum(1 for wo in self.work_orders.values() if wo['status'] == 'In Progress')
        completed_work_orders = sum(1 for wo in self.work_orders.values() if wo['status'] == 'Completed')
        critical_work_orders = sum(1 for wo in self.work_orders.values() if wo['priority'] == 'Critical')
        
        # Calculate average completion time
        completed_times = []
        for wo in self.work_orders.values():
            if wo['status'] == 'Completed' and wo['actual_hours']:
                completed_times.append(wo['actual_hours'])
        
        avg_completion_time = sum(completed_times) / len(completed_times) if completed_times else 0
        
        return {
            'total_work_orders': total_work_orders,
            'open_work_orders': open_work_orders,
            'in_progress_work_orders': in_progress_work_orders,
            'completed_work_orders': completed_work_orders,
            'critical_work_orders': critical_work_orders,
            'completion_rate': (completed_work_orders / total_work_orders * 100) if total_work_orders > 0 else 0,
            'average_completion_time': round(avg_completion_time, 1),
            'total_estimated_cost': sum(wo['estimated_cost'] for wo in self.work_orders.values()),
            'total_actual_cost': sum(wo['actual_cost'] for wo in self.work_orders.values() if wo['actual_cost']),
            'work_orders_by_type': self._get_work_orders_by_type(),
            'work_orders_by_priority': self._get_work_orders_by_priority()
        }
    
    def _get_work_orders_by_type(self):
        """Get work orders distribution by type"""
        type_counts = {}
        for wo in self.work_orders.values():
            wo_type = wo['type']
            type_counts[wo_type] = type_counts.get(wo_type, 0) + 1
        return type_counts
    
    def _get_work_orders_by_priority(self):
        """Get work orders distribution by priority"""
        priority_counts = {}
        for wo in self.work_orders.values():
            priority = wo['priority']
            priority_counts[priority] = priority_counts.get(priority, 0) + 1
        return priority_counts
    
    def get_maintenance_schedule_summary(self):
        """Get maintenance schedule summary"""
        total_schedules = len(self.maintenance_schedules)
        overdue_schedules = sum(1 for s in self.maintenance_schedules.values() 
                               if s['next_due'] < datetime.now())
        upcoming_schedules = sum(1 for s in self.maintenance_schedules.values() 
                               if datetime.now() <= s['next_due'] <= datetime.now() + timedelta(days=7))
        
        return {
            'total_schedules': total_schedules,
            'overdue_schedules': overdue_schedules,
            'upcoming_schedules': upcoming_schedules,
            'compliance_rate': ((total_schedules - overdue_schedules) / total_schedules * 100) if total_schedules > 0 else 0,
            'total_estimated_cost': sum(s['estimated_cost'] for s in self.maintenance_schedules.values()),
            'schedules_by_type': self._get_schedules_by_type()
        }
    
    def _get_schedules_by_type(self):
        """Get maintenance schedules distribution by type"""
        type_counts = {}
        for schedule in self.maintenance_schedules.values():
            schedule_type = schedule['maintenance_type']
            type_counts[schedule_type] = type_counts.get(schedule_type, 0) + 1
        return type_counts
    
    def get_asset_performance_analytics(self, asset_id: str = None):
        """Get asset performance analytics"""
        if asset_id:
            if asset_id not in self.asset_performance_data:
                return None
            
            performance_data = self.asset_performance_data[asset_id]
            
            # Calculate performance metrics
            avg_availability = sum(p['availability'] for p in performance_data) / len(performance_data)
            avg_efficiency = sum(p['efficiency'] for p in performance_data) / len(performance_data)
            total_downtime = sum(p['downtime_hours'] for p in performance_data)
            total_incidents = sum(p['incidents'] for p in performance_data)
            total_maintenance_cost = sum(p['maintenance_cost'] for p in performance_data)
            
            return {
                'asset_id': asset_id,
                'average_availability': round(avg_availability * 100, 2),
                'average_efficiency': round(avg_efficiency * 100, 2),
                'total_downtime_hours': round(total_downtime, 1),
                'total_incidents': total_incidents,
                'total_maintenance_cost': round(total_maintenance_cost, 2),
                'performance_trend': self._calculate_performance_trend(performance_data),
                'reliability_score': self._calculate_reliability_score(performance_data)
            }
        else:
            # Fleet-wide analytics
            fleet_metrics = []
            for aid in self.asset_performance_data.keys():
                asset_metrics = self.get_asset_performance_analytics(aid)
                if asset_metrics:
                    fleet_metrics.append(asset_metrics)
            
            if not fleet_metrics:
                return None
            
            return {
                'fleet_average_availability': round(sum(m['average_availability'] for m in fleet_metrics) / len(fleet_metrics), 2),
                'fleet_average_efficiency': round(sum(m['average_efficiency'] for m in fleet_metrics) / len(fleet_metrics), 2),
                'fleet_total_downtime': round(sum(m['total_downtime_hours'] for m in fleet_metrics), 1),
                'fleet_total_incidents': sum(m['total_incidents'] for m in fleet_metrics),
                'fleet_total_maintenance_cost': round(sum(m['total_maintenance_cost'] for m in fleet_metrics), 2),
                'top_performers': sorted(fleet_metrics, key=lambda x: x['reliability_score'], reverse=True)[:5],
                'underperformers': sorted(fleet_metrics, key=lambda x: x['reliability_score'])[:5]
            }
    
    def _calculate_performance_trend(self, performance_data):
        """Calculate performance trend over time"""
        if len(performance_data) < 30:
            return "Insufficient Data"
        
        # Use last 30 days for trend calculation
        recent_data = performance_data[-30:]
        older_data = performance_data[-60:-30] if len(performance_data) >= 60 else performance_data[:-30]
        
        recent_avg = sum(p['availability'] for p in recent_data) / len(recent_data)
        older_avg = sum(p['availability'] for p in older_data) / len(older_data)
        
        trend_change = recent_avg - older_avg
        
        if trend_change > 0.02:
            return "Improving"
        elif trend_change < -0.02:
            return "Declining"
        else:
            return "Stable"
    
    def _calculate_reliability_score(self, performance_data):
        """Calculate reliability score based on performance data"""
        if not performance_data:
            return 0
        
        # Factors: availability, efficiency, incidents, maintenance cost
        avg_availability = sum(p['availability'] for p in performance_data) / len(performance_data)
        avg_efficiency = sum(p['efficiency'] for p in performance_data) / len(performance_data)
        total_incidents = sum(p['incidents'] for p in performance_data)
        avg_maintenance_cost = sum(p['maintenance_cost'] for p in performance_data) / len(performance_data)
        
        # Calculate score (0-100)
        score = (avg_availability * 40) + (avg_efficiency * 30) + (20 - min(20, total_incidents * 2))
        
        # Penalty for high maintenance costs
        if avg_maintenance_cost > 1000:
            score -= min(10, (avg_maintenance_cost - 1000) / 100)
        
        return max(0, min(100, round(score, 1)))
    
    def train_predictive_maintenance_model(self):
        """Train predictive maintenance model"""
        try:
            # Prepare training data
            features = []
            targets = []
            
            for asset_id, asset in self.assets.items():
                if asset_id in self.asset_performance_data:
                    performance_data = self.asset_performance_data[asset_id]
                    
                    # Use recent performance data
                    recent_data = performance_data[-30:] if len(performance_data) >= 30 else performance_data
                    
                    # Calculate features
                    avg_availability = sum(p['availability'] for p in recent_data) / len(recent_data)
                    avg_efficiency = sum(p['efficiency'] for p in recent_data) / len(recent_data)
                    total_incidents = sum(p['incidents'] for p in recent_data)
                    avg_maintenance_cost = sum(p['maintenance_cost'] for p in recent_data) / len(recent_data)
                    
                    # Asset characteristics
                    age_days = (datetime.now() - asset['installation_date']).days
                    operational_hours = asset['operational_hours']
                    failure_rate = asset['failure_rate']
                    
                    feature_vector = [
                        avg_availability,
                        avg_efficiency,
                        total_incidents,
                        avg_maintenance_cost,
                        age_days / 365,  # Age in years
                        operational_hours / 1000,  # Operational hours in thousands
                        failure_rate,
                        asset['energy_consumption'] / 100,  # Normalized energy consumption
                        asset['efficiency_rating']
                    ]
                    
                    features.append(feature_vector)
                    
                    # Target: days until next maintenance needed
                    days_since_maintenance = (datetime.now() - asset['last_maintenance']).days
                    days_until_next = (asset['next_maintenance'] - datetime.now()).days
                    
                    # Create target: maintenance urgency score (0-100)
                    urgency_score = min(100, max(0, 100 - days_until_next + (days_since_maintenance * 0.1)))
                    targets.append(urgency_score)
            
            if len(features) < 10:
                return False
            
            # Train model
            X = np.array(features)
            y = np.array(targets)
            
            self.predictive_model = RandomForestRegressor(n_estimators=100, random_state=42)
            self.predictive_model.fit(X, y)
            
            self.is_trained = True
            return True
            
        except Exception as e:
            print(f"Predictive maintenance model training error: {e}")
            return False
    
    def predict_maintenance_needs(self, asset_id: str = None):
        """Predict maintenance needs for assets"""
        if not self.is_trained:
            return None
        
        try:
            if asset_id:
                # Predict for specific asset
                if asset_id not in self.assets or asset_id not in self.asset_performance_data:
                    return None
                
                asset = self.assets[asset_id]
                performance_data = self.asset_performance_data[asset_id]
                
                # Prepare features
                recent_data = performance_data[-30:] if len(performance_data) >= 30 else performance_data
                avg_availability = sum(p['availability'] for p in recent_data) / len(recent_data)
                avg_efficiency = sum(p['efficiency'] for p in recent_data) / len(recent_data)
                total_incidents = sum(p['incidents'] for p in recent_data)
                avg_maintenance_cost = sum(p['maintenance_cost'] for p in recent_data) / len(recent_data)
                
                age_days = (datetime.now() - asset['installation_date']).days
                
                feature_vector = [
                    avg_availability,
                    avg_efficiency,
                    total_incidents,
                    avg_maintenance_cost,
                    age_days / 365,
                    asset['operational_hours'] / 1000,
                    asset['failure_rate'],
                    asset['energy_consumption'] / 100,
                    asset['efficiency_rating']
                ]
                
                urgency_score = self.predictive_model.predict([feature_vector])[0]
                
                return {
                    'asset_id': asset_id,
                    'urgency_score': round(urgency_score, 1),
                    'recommended_action': self._get_maintenance_recommendation(urgency_score),
                    'predicted_cost': self._predict_maintenance_cost(asset_id, urgency_score),
                    'confidence': random.uniform(0.7, 0.95)
                }
            else:
                # Predict for all assets
                predictions = []
                for aid in self.assets.keys():
                    prediction = self.predict_maintenance_needs(aid)
                    if prediction:
                        predictions.append(prediction)
                
                return sorted(predictions, key=lambda x: x['urgency_score'], reverse=True)
                
        except Exception as e:
            print(f"Maintenance prediction error: {e}")
            return None
    
    def _get_maintenance_recommendation(self, urgency_score):
        """Get maintenance recommendation based on urgency score"""
        if urgency_score >= 80:
            return "Immediate maintenance required"
        elif urgency_score >= 60:
            return "Schedule maintenance within 7 days"
        elif urgency_score >= 40:
            return "Schedule maintenance within 30 days"
        elif urgency_score >= 20:
            return "Monitor closely, schedule within 60 days"
        else:
            return "Continue routine monitoring"
    
    def _predict_maintenance_cost(self, asset_id, urgency_score):
        """Predict maintenance cost based on urgency score"""
        base_cost = self.assets[asset_id]['maintenance_cost']
        
        # Adjust cost based on urgency
        if urgency_score >= 80:
            cost_multiplier = random.uniform(1.5, 2.5)
        elif urgency_score >= 60:
            cost_multiplier = random.uniform(1.2, 1.8)
        elif urgency_score >= 40:
            cost_multiplier = random.uniform(1.0, 1.5)
        else:
            cost_multiplier = random.uniform(0.8, 1.2)
        
        return round(base_cost * cost_multiplier, 2)
    
    def get_ai_recommendations(self):
        """Get AI-powered recommendations for asset management"""
        recommendations = []
        
        # Get asset summary
        asset_summary = self.get_asset_summary()
        work_order_summary = self.get_work_orders_summary()
        
        # Critical assets recommendation
        if asset_summary['critical_assets'] > 0:
            recommendations.append({
                'type': 'Critical Assets',
                'priority': 'High',
                'message': f"🚨 {asset_summary['critical_assets']} critical assets require immediate attention",
                'action': 'Review critical asset status and prioritize maintenance',
                'impact': 'High'
            })
        
        # Overdue maintenance recommendation
        schedule_summary = self.get_maintenance_schedule_summary()
        if schedule_summary['overdue_schedules'] > 0:
            recommendations.append({
                'type': 'Overdue Maintenance',
                'priority': 'High',
                'message': f"⏰ {schedule_summary['overdue_schedules']} maintenance schedules are overdue",
                'action': 'Reschedule overdue maintenance activities',
                'impact': 'Medium'
            })
        
        # High maintenance cost recommendation
        if asset_summary['total_maintenance_cost'] > 500000:  # Threshold
            recommendations.append({
                'type': 'Cost Optimization',
                'priority': 'Medium',
                'message': f"💰 Total maintenance cost is high: ₹{asset_summary['total_maintenance_cost']:,.0f}",
                'action': 'Review maintenance strategies and consider preventive measures',
                'impact': 'Medium'
            })
        
        # Low availability recommendation
        if asset_summary['availability_rate'] < 90:
            recommendations.append({
                'type': 'Availability',
                'priority': 'High',
                'message': f"📉 Asset availability is below 90%: {asset_summary['availability_rate']:.1f}%",
                'action': 'Investigate causes of low availability and implement improvements',
                'impact': 'High'
            })
        
        # Work order backlog recommendation
        if work_order_summary['open_work_orders'] > 10:
            recommendations.append({
                'type': 'Work Order Backlog',
                'priority': 'Medium',
                'message': f"📋 High number of open work orders: {work_order_summary['open_work_orders']}",
                'action': 'Increase maintenance resources or prioritize critical work orders',
                'impact': 'Medium'
            })
        
        return recommendations
    
    def export_asset_report(self, format='json'):
        """Export comprehensive asset report"""
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'asset_summary': self.get_asset_summary(),
            'work_orders_summary': self.get_work_orders_summary(),
            'maintenance_schedule_summary': self.get_maintenance_schedule_summary(),
            'performance_analytics': self.get_asset_performance_analytics(),
            'ai_recommendations': self.get_ai_recommendations(),
            'assets': list(self.assets.values()),
            'work_orders': list(self.work_orders.values()),
            'maintenance_schedules': list(self.maintenance_schedules.values())
        }
        
        if format == 'json':
            return json.dumps(report_data, indent=2, default=str)
        elif format == 'csv':
            # Export assets as CSV
            df = pd.DataFrame(list(self.assets.values()))
            return df.to_csv(index=False)
        
        return report_data
    
    def get_dashboard_metrics(self):
        """Get metrics for dashboard display"""
        asset_summary = self.get_asset_summary()
        work_order_summary = self.get_work_orders_summary()
        schedule_summary = self.get_maintenance_schedule_summary()
        
        return {
            'total_assets': asset_summary['total_assets'],
            'operational_assets': asset_summary['operational_assets'],
            'critical_assets': asset_summary['critical_assets'],
            'availability_rate': asset_summary['availability_rate'],
            'health_score': asset_summary['average_health_score'],
            'open_work_orders': work_order_summary['open_work_orders'],
            'critical_work_orders': work_order_summary['critical_work_orders'],
            'completion_rate': work_order_summary['completion_rate'],
            'overdue_schedules': schedule_summary['overdue_schedules'],
            'upcoming_schedules': schedule_summary['upcoming_schedules'],
            'compliance_rate': schedule_summary['compliance_rate']
        }
