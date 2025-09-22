import os
import random
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import IsolationForest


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
            'humidity': {},
            'pressure': {},
            'speed': {},
            'brake_force': {},
            'door_status': {},
            'passenger_count': {},
            'energy_consumption': {}
        }
        self.sensor_data = {}
        self.anomaly_detector = None
        self.is_trained = False
        
        # Enhanced features
        self.sensor_networks = {
            'train_sensors': ['vibration', 'temperature', 'noise', 'speed', 'brake_force', 'door_status', 'passenger_count', 'energy_consumption'],
            'station_sensors': ['air_quality', 'humidity', 'pressure', 'temperature', 'passenger_count'],
            'track_sensors': ['vibration', 'temperature', 'pressure', 'weight']
        }
        self.sensor_alerts_history = []
        self.predictive_models = {}
        self.sensor_calibration_data = {}
        self.real_time_streams = {}
        
    def initialize_sensors(self, trainsets):
        """Initialize enhanced sensors for all trainsets"""
        for trainset in trainsets:
            trainset_id = trainset['id']
            
            # Initialize comprehensive sensor data structure
            self.sensor_data[trainset_id] = {
                'vibration': {
                    'current': random.uniform(0.1, 2.0),  # mm/s
                    'threshold': 2.5,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'mm/s',
                    'location': 'Bogie',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'temperature': {
                    'current': random.uniform(20, 35),  # Celsius
                    'threshold': 40,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': '°C',
                    'location': 'Cab',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'noise': {
                    'current': random.uniform(60, 85),  # dB
                    'threshold': 90,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'dB',
                    'location': 'Passenger Area',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'air_quality': {
                    'current': random.uniform(50, 150),  # AQI
                    'threshold': 200,
                    'status': 'Good',
                    'last_update': datetime.now(),
                    'unit': 'AQI',
                    'location': 'Passenger Area',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'weight': {
                    'current': random.uniform(200, 400),  # tons
                    'capacity': 450,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'tons',
                    'location': 'Load Cell',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'humidity': {
                    'current': random.uniform(40, 80),  # %
                    'threshold': 85,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': '%',
                    'location': 'Passenger Area',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'pressure': {
                    'current': random.uniform(1000, 1020),  # hPa
                    'threshold': 1050,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'hPa',
                    'location': 'Cab',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'speed': {
                    'current': random.uniform(0, 80),  # km/h
                    'threshold': 85,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'km/h',
                    'location': 'Wheel',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'brake_force': {
                    'current': random.uniform(0, 100),  # %
                    'threshold': 95,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': '%',
                    'location': 'Brake System',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'door_status': {
                    'current': random.choice(['Open', 'Closed', 'Opening', 'Closing']),
                    'threshold': 'Error',
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'Status',
                    'location': 'Door System',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'passenger_count': {
                    'current': random.randint(0, 200),  # passengers
                    'threshold': 250,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'passengers',
                    'location': 'Passenger Area',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                },
                'energy_consumption': {
                    'current': random.uniform(50, 500),  # kWh
                    'threshold': 600,
                    'status': 'Normal',
                    'last_update': datetime.now(),
                    'unit': 'kWh',
                    'location': 'Power System',
                    'calibration_date': datetime.now() - timedelta(days=random.randint(30, 180))
                }
            }
            
            # Initialize calibration data
            self.sensor_calibration_data[trainset_id] = {
                'last_calibration': datetime.now() - timedelta(days=random.randint(30, 180)),
                'next_calibration': datetime.now() + timedelta(days=random.randint(30, 180)),
                'calibration_status': random.choice(['Valid', 'Expiring Soon', 'Overdue']),
                'calibration_accuracy': random.uniform(0.95, 0.99)
            }
            
            # Initialize real-time stream
            self.real_time_streams[trainset_id] = {
                'active': True,
                'update_frequency': random.choice([1, 5, 10]),  # seconds
                'data_points': [],
                'last_stream_update': datetime.now()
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
            'analysis_period': f'{hours} hours',
            'trends': {},
            'recommendations': []
        }
        
        # Analyze trends for each sensor
        for sensor_type, data in sensors.items():
            current_value = data['current']
            
            # Simulate trend analysis
            if sensor_type == 'vibration':
                if current_value > 1.5:
                    trend_analysis['trends'][sensor_type] = 'Increasing'
                    trend_analysis['recommendations'].append('Monitor vibration levels closely')
                else:
                    trend_analysis['trends'][sensor_type] = 'Stable'
            
            elif sensor_type == 'temperature':
                if current_value > 30:
                    trend_analysis['trends'][sensor_type] = 'Increasing'
                    trend_analysis['recommendations'].append('Check cooling systems')
                else:
                    trend_analysis['trends'][sensor_type] = 'Stable'
            
            elif sensor_type == 'noise':
                if current_value > 80:
                    trend_analysis['trends'][sensor_type] = 'Increasing'
                    trend_analysis['recommendations'].append('Investigate noise sources')
                else:
                    trend_analysis['trends'][sensor_type] = 'Stable'
            
            else:
                trend_analysis['trends'][sensor_type] = 'Stable'
        
        return trend_analysis
    
    def get_sensor_network_status(self):
        """Get status of all sensor networks"""
        network_status = {}
        
        for network_name, sensor_types in self.sensor_networks.items():
            total_sensors = 0
            active_sensors = 0
            alert_sensors = 0
            
            for trainset_id in self.sensor_data.keys():
                for sensor_type in sensor_types:
                    if sensor_type in self.sensor_data[trainset_id]:
                        total_sensors += 1
                        sensor_data = self.sensor_data[trainset_id][sensor_type]
                        
                        if sensor_data['status'] == 'Normal':
                            active_sensors += 1
                        else:
                            alert_sensors += 1
            
            network_status[network_name] = {
                'total_sensors': total_sensors,
                'active_sensors': active_sensors,
                'alert_sensors': alert_sensors,
                'health_percentage': (active_sensors / total_sensors * 100) if total_sensors > 0 else 0,
                'sensor_types': sensor_types
            }
        
        return network_status
    
    def get_calibration_status(self):
        """Get calibration status for all sensors"""
        calibration_summary = {
            'total_sensors': 0,
            'calibrated_sensors': 0,
            'expiring_soon': 0,
            'overdue': 0,
            'calibration_details': {}
        }
        
        for trainset_id, calibration_data in self.sensor_calibration_data.items():
            calibration_summary['total_sensors'] += len(self.sensor_data.get(trainset_id, {}))
            
            status = calibration_data['calibration_status']
            if status == 'Valid':
                calibration_summary['calibrated_sensors'] += len(self.sensor_data.get(trainset_id, {}))
            elif status == 'Expiring Soon':
                calibration_summary['expiring_soon'] += len(self.sensor_data.get(trainset_id, {}))
            elif status == 'Overdue':
                calibration_summary['overdue'] += len(self.sensor_data.get(trainset_id, {}))
            
            calibration_summary['calibration_details'][trainset_id] = calibration_data
        
        return calibration_summary
    
    def get_real_time_streams_status(self):
        """Get status of real-time data streams"""
        streams_status = {
            'total_streams': len(self.real_time_streams),
            'active_streams': 0,
            'inactive_streams': 0,
            'stream_details': {}
        }
        
        for trainset_id, stream_data in self.real_time_streams.items():
            if stream_data['active']:
                streams_status['active_streams'] += 1
            else:
                streams_status['inactive_streams'] += 1
            
            streams_status['stream_details'][trainset_id] = {
                'active': stream_data['active'],
                'update_frequency': stream_data['update_frequency'],
                'data_points_count': len(stream_data['data_points']),
                'last_update': stream_data['last_stream_update']
            }
        
        return streams_status
    
    def generate_sensor_insights(self):
        """Generate comprehensive sensor insights"""
        # Calculate total sensors and data points
        total_sensors = 0
        total_data_points = 0
        
        for trainset_id, sensors in self.sensor_data.items():
            total_sensors += len(sensors)
            # Estimate data points (assuming each sensor generates data every minute)
            total_data_points += len(sensors) * 1440  # 1440 minutes per day
        
        insights = {
            'total_sensors': total_sensors,
            'total_data_points': total_data_points,
            'network_status': self.get_sensor_network_status(),
            'calibration_status': self.get_calibration_status(),
            'streams_status': self.get_real_time_streams_status(),
            'fleet_sensor_summary': self.get_fleet_sensor_summary(),
            'recommendations': self._generate_sensor_recommendations(),
            'performance_metrics': self._calculate_performance_metrics()
        }
        
        return insights
    
    def _generate_sensor_recommendations(self):
        """Generate recommendations based on sensor data"""
        recommendations = []
        
        # Calibration recommendations
        calibration_status = self.get_calibration_status()
        if calibration_status['overdue'] > 0:
            recommendations.append({
                'type': 'Calibration',
                'priority': 'High',
                'message': f"🚨 {calibration_status['overdue']} sensors have overdue calibration",
                'action': 'Schedule immediate calibration for overdue sensors'
            })
        
        if calibration_status['expiring_soon'] > 0:
            recommendations.append({
                'type': 'Calibration',
                'priority': 'Medium',
                'message': f"⚠️ {calibration_status['expiring_soon']} sensors need calibration soon",
                'action': 'Plan calibration schedule for expiring sensors'
            })
        
        # Network health recommendations
        network_status = self.get_sensor_network_status()
        for network_name, status in network_status.items():
            if status['health_percentage'] < 90:
                recommendations.append({
                    'type': 'Network Health',
                    'priority': 'Medium',
                    'message': f"📡 {network_name} network health is {status['health_percentage']:.1f}%",
                    'action': f'Investigate {status["alert_sensors"]} sensors with alerts in {network_name}'
                })
        
        # Stream recommendations
        streams_status = self.get_real_time_streams_status()
        if streams_status['inactive_streams'] > 0:
            recommendations.append({
                'type': 'Data Streams',
                'priority': 'High',
                'message': f"📊 {streams_status['inactive_streams']} data streams are inactive",
                'action': 'Restart inactive data streams to ensure real-time monitoring'
            })
        
        return recommendations
    
    def _calculate_performance_metrics(self):
        """Calculate sensor performance metrics"""
        metrics = {
            'data_availability': 0,
            'alert_response_time': 0,
            'calibration_accuracy': 0,
            'network_reliability': 0
        }
        
        # Calculate data availability
        total_updates = 0
        successful_updates = 0
        
        for trainset_id, sensors in self.sensor_data.items():
            for sensor_type, sensor_data in sensors.items():
                total_updates += 1
                if sensor_data['status'] != 'Error':
                    successful_updates += 1
        
        metrics['data_availability'] = (successful_updates / total_updates * 100) if total_updates > 0 else 0
        
        # Calculate calibration accuracy
        total_accuracy = 0
        calibration_count = 0
        
        for calibration_data in self.sensor_calibration_data.values():
            total_accuracy += calibration_data['calibration_accuracy']
            calibration_count += 1
        
        metrics['calibration_accuracy'] = (total_accuracy / calibration_count * 100) if calibration_count > 0 else 0
        
        # Calculate network reliability
        total_health = 0
        network_count = 0
        
        network_status = self.get_sensor_network_status()
        for status in network_status.values():
            total_health += status['health_percentage']
            network_count += 1
        
        metrics['network_reliability'] = (total_health / network_count) if network_count > 0 else 0
        
        # Calculate alert response time (simulated)
        metrics['alert_response_time'] = random.uniform(30, 120)  # seconds
        
        return metrics
    
    def get_sensor_dashboard_data(self):
        """Get comprehensive sensor data for dashboard"""
        return {
            'insights': self.generate_sensor_insights(),
            'alerts': self.sensor_alerts_history[-10:],  # Last 10 alerts
            'real_time_data': self._get_sample_real_time_data(),
            'performance_trends': self._get_performance_trends(),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_sample_real_time_data(self):
        """Get sample real-time data for dashboard"""
        sample_data = {}
        
        # Get data from first 5 trainsets
        count = 0
        for trainset_id, sensors in self.sensor_data.items():
            if count >= 5:
                break
            
            sample_data[trainset_id] = {
                'timestamp': datetime.now().isoformat(),
                'sensors': {}
            }
            
            # Get key sensor readings
            key_sensors = ['temperature', 'vibration', 'speed', 'passenger_count', 'energy_consumption']
            for sensor_type in key_sensors:
                if sensor_type in sensors:
                    sample_data[trainset_id]['sensors'][sensor_type] = {
                        'value': sensors[sensor_type]['current'],
                        'unit': sensors[sensor_type]['unit'],
                        'status': sensors[sensor_type]['status']
                    }
            
            count += 1
        
        return sample_data
    
    def _get_performance_trends(self):
        """Get performance trends for sensors"""
        trends = {
            'temperature_trend': 'Stable',
            'vibration_trend': 'Increasing',
            'energy_efficiency_trend': 'Improving',
            'passenger_load_trend': 'Variable',
            'maintenance_needs_trend': 'Stable'
        }
        
        return trends
    
    def export_sensor_report(self, format='json'):
        """Export comprehensive sensor report"""
        report_data = {
            'timestamp': datetime.now().isoformat(),
            'sensor_insights': self.generate_sensor_insights(),
            'sensor_data': dict(list(self.sensor_data.items())[:10]),  # First 10 trainsets
            'calibration_data': self.sensor_calibration_data,
            'streams_data': self.real_time_streams,
            'alerts_history': self.sensor_alerts_history[-50:]  # Last 50 alerts
        }
        
        if format == 'json':
            import json
            return json.dumps(report_data, indent=2, default=str)
        elif format == 'csv':
            # Export sensor data as CSV
            csv_data = []
            for trainset_id, sensors in self.sensor_data.items():
                for sensor_type, sensor_data in sensors.items():
                    csv_data.append({
                        'trainset_id': trainset_id,
                        'sensor_type': sensor_type,
                        'current_value': sensor_data['current'],
                        'unit': sensor_data['unit'],
                        'status': sensor_data['status'],
                        'location': sensor_data['location'],
                        'last_update': sensor_data['last_update']
                    })
            
            df = pd.DataFrame(csv_data)
            return df.to_csv(index=False)
        
        return report_data


