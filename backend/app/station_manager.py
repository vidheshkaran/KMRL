"""
Station management classes for KMRL Backend
Contains SmartStationManager and related station management functionality
"""

import pandas as pd
import numpy as np
import random
import os
from datetime import datetime
from sklearn.ensemble import RandomForestRegressor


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
        
    def initialize_stations(self, datasets_dir):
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
                print("No station data available")
        except Exception as e:
            print(f"Error loading stations: {e}")
            print("No station data available")
    
    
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



