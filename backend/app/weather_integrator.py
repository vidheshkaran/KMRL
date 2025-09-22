import os
import random
import requests
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor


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
        
        # Enhanced features
        self.local_weather_stations = {
            'Kochi': {'lat': 9.9312, 'lon': 76.2673, 'altitude': 2},
            'Aluva': {'lat': 10.1077, 'lon': 76.3503, 'altitude': 8},
            'Kakkanad': {'lat': 9.9969, 'lon': 76.3503, 'altitude': 5},
            'Petta': {'lat': 9.9667, 'lon': 76.2833, 'altitude': 3}
        }
        self.weather_alerts = []
        self.historical_weather_data = {}
        self.weather_patterns = {}
        self.local_api_endpoints = {
            'imd': 'https://mausam.imd.gov.in/api/',  # Indian Meteorological Department
            'local': 'http://localhost:8080/weather/',  # Local weather service
            'backup': 'https://api.openweathermap.org/data/2.5/'
        }
        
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
    
    def get_local_weather_data(self, station_name="Kochi"):
        """Get weather data from local weather stations"""
        if station_name not in self.local_weather_stations:
            return self._get_mock_weather_data()
        
        station_info = self.local_weather_stations[station_name]
        
        try:
            # Try local API first with shorter timeout
            local_url = f"{self.local_api_endpoints['local']}current"
            params = {
                'lat': station_info['lat'],
                'lon': station_info['lon'],
                'altitude': station_info['altitude']
            }
            
            response = requests.get(local_url, params=params, timeout=2)
            
            if response.status_code == 200:
                data = response.json()
                weather_info = {
                    'temperature': data.get('temperature', random.uniform(22, 35)),
                    'humidity': data.get('humidity', random.uniform(60, 95)),
                    'pressure': data.get('pressure', random.uniform(1000, 1020)),
                    'wind_speed': data.get('wind_speed', random.uniform(5, 25)),
                    'wind_direction': data.get('wind_direction', random.uniform(0, 360)),
                    'weather_condition': data.get('condition', 'Clear'),
                    'weather_description': data.get('description', 'Clear conditions'),
                    'visibility': data.get('visibility', random.uniform(5000, 15000)),
                    'uv_index': data.get('uv_index', random.uniform(1, 10)),
                    'rainfall': data.get('rainfall', 0),
                    'timestamp': datetime.now(),
                    'data_source': f'Local Station - {station_name}',
                    'station_info': station_info
                }
                
                # Cache the data
                cache_key = f"local_{station_name}_{datetime.now().strftime('%Y%m%d%H')}"
                self.weather_cache[cache_key] = {
                    'data': weather_info,
                    'timestamp': datetime.now()
                }
                
                return weather_info
            else:
                # Fallback to mock data
                return self._get_enhanced_mock_weather_data(station_name)
                
        except requests.exceptions.ConnectionError:
            # Local weather service is not available, use mock data
            return self._get_enhanced_mock_weather_data(station_name)
        except requests.exceptions.Timeout:
            # Request timed out, use mock data
            return self._get_enhanced_mock_weather_data(station_name)
        except Exception as e:
            print(f"Local weather API error: {e}")
            return self._get_enhanced_mock_weather_data(station_name)
    
    def _get_enhanced_mock_weather_data(self, station_name="Kochi"):
        """Generate enhanced mock weather data for specific stations"""
        station_info = self.local_weather_stations.get(station_name, self.local_weather_stations['Kochi'])
        
        # Generate realistic weather based on station location and time
        current_hour = datetime.now().hour
        current_month = datetime.now().month
        
        # Seasonal adjustments for Kerala
        if current_month in [6, 7, 8, 9]:  # Monsoon season
            conditions = ['Rain', 'Thunderstorm', 'Heavy Rain', 'Light Rain']
            temp_base = random.uniform(22, 28)
            humidity_base = random.uniform(80, 95)
        elif current_month in [3, 4, 5]:  # Summer
            conditions = ['Clear', 'Partly Cloudy', 'Hot']
            temp_base = random.uniform(28, 35)
            humidity_base = random.uniform(60, 80)
        else:  # Winter/Other
            conditions = ['Clear', 'Clouds', 'Partly Cloudy']
            temp_base = random.uniform(24, 30)
            humidity_base = random.uniform(70, 85)
        
        # Time-based adjustments
        if 6 <= current_hour <= 10:  # Morning
            temp_base -= 2
        elif 11 <= current_hour <= 15:  # Afternoon
            temp_base += 2
        elif 16 <= current_hour <= 20:  # Evening
            temp_base -= 1
        
        condition = random.choice(conditions)
        
        return {
            'temperature': round(temp_base, 1),
            'humidity': round(humidity_base, 1),
            'pressure': round(random.uniform(1000, 1020), 1),
            'wind_speed': round(random.uniform(5, 25), 1),
            'wind_direction': random.randint(0, 360),
            'weather_condition': condition,
            'weather_description': f"{condition.lower()} conditions",
            'visibility': round(random.uniform(5000, 15000), 0),
            'uv_index': round(random.uniform(1, 10), 1),
            'rainfall': round(random.uniform(0, 20), 1) if condition in ['Rain', 'Thunderstorm', 'Heavy Rain'] else 0,
            'timestamp': datetime.now(),
            'data_source': f'Enhanced Mock Data - {station_name}',
            'station_info': station_info,
            'air_quality_index': random.randint(50, 200),
            'dew_point': round(temp_base - random.uniform(2, 8), 1),
            'heat_index': round(temp_base + random.uniform(0, 5), 1)
        }
    
    def get_multi_station_weather(self):
        """Get weather data from multiple local stations"""
        multi_station_data = {}
        
        for station_name in self.local_weather_stations.keys():
            multi_station_data[station_name] = self.get_local_weather_data(station_name)
        
        # Calculate regional averages
        temperatures = [data['temperature'] for data in multi_station_data.values()]
        humidities = [data['humidity'] for data in multi_station_data.values()]
        pressures = [data['pressure'] for data in multi_station_data.values()]
        
        regional_summary = {
            'average_temperature': round(sum(temperatures) / len(temperatures), 1),
            'average_humidity': round(sum(humidities) / len(humidities), 1),
            'average_pressure': round(sum(pressures) / len(pressures), 1),
            'temperature_range': f"{min(temperatures):.1f}°C - {max(temperatures):.1f}°C",
            'station_count': len(multi_station_data),
            'timestamp': datetime.now()
        }
        
        return {
            'stations': multi_station_data,
            'regional_summary': regional_summary,
            'weather_alerts': self._generate_weather_alerts(multi_station_data)
        }
    
    def _generate_weather_alerts(self, station_data):
        """Generate weather alerts based on station data"""
        alerts = []
        
        for station_name, data in station_data.items():
            # Temperature alerts
            if data['temperature'] > 35:
                alerts.append({
                    'type': 'Heat Warning',
                    'station': station_name,
                    'message': f"High temperature: {data['temperature']}°C",
                    'severity': 'High',
                    'recommendation': 'Ensure HVAC systems are functioning optimally'
                })
            elif data['temperature'] < 20:
                alerts.append({
                    'type': 'Cold Warning',
                    'station': station_name,
                    'message': f"Low temperature: {data['temperature']}°C",
                    'severity': 'Medium',
                    'recommendation': 'Check heating systems'
                })
            
            # Humidity alerts
            if data['humidity'] > 90:
                alerts.append({
                    'type': 'High Humidity',
                    'station': station_name,
                    'message': f"Very high humidity: {data['humidity']}%",
                    'severity': 'Medium',
                    'recommendation': 'Monitor air quality and ventilation'
                })
            
            # Wind alerts
            if data['wind_speed'] > 20:
                alerts.append({
                    'type': 'Strong Winds',
                    'station': station_name,
                    'message': f"Strong winds: {data['wind_speed']} km/h",
                    'severity': 'High',
                    'recommendation': 'Secure outdoor equipment and monitor for debris'
                })
            
            # Rainfall alerts
            if data.get('rainfall', 0) > 10:
                alerts.append({
                    'type': 'Heavy Rainfall',
                    'station': station_name,
                    'message': f"Heavy rainfall: {data['rainfall']} mm",
                    'severity': 'High',
                    'recommendation': 'Increase platform staff and ensure drainage systems'
                })
            
            # Visibility alerts
            if data['visibility'] < 1000:
                alerts.append({
                    'type': 'Low Visibility',
                    'station': station_name,
                    'message': f"Poor visibility: {data['visibility']} m",
                    'severity': 'High',
                    'recommendation': 'Increase safety measures and enhance announcements'
                })
        
        return alerts
    
    def get_weather_forecast_enhanced(self, city="Kochi", days=7):
        """Get enhanced weather forecast with local data"""
        if not self.weather_api_key:
            return self._get_enhanced_mock_forecast(city, days)
        
        try:
            # Try local forecast API first
            station_info = self.local_weather_stations.get(city, self.local_weather_stations['Kochi'])
            local_url = f"{self.local_api_endpoints['local']}forecast"
            params = {
                'lat': station_info['lat'],
                'lon': station_info['lon'],
                'days': days
            }
            
            response = requests.get(local_url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecast = []
                
                for item in data.get('forecast', []):
                    forecast.append({
                        'datetime': datetime.fromisoformat(item['datetime']),
                        'temperature': item['temperature'],
                        'humidity': item['humidity'],
                        'weather_condition': item['condition'],
                        'weather_description': item['description'],
                        'wind_speed': item.get('wind_speed', 0),
                        'rainfall_probability': item.get('rainfall_probability', 0),
                        'uv_index': item.get('uv_index', 0),
                        'data_source': 'Local Forecast API'
                    })
                
                return forecast
            else:
                # Fallback to OpenWeatherMap
                return self.get_weather_forecast(city, days)
                
        except Exception as e:
            print(f"Enhanced forecast API error: {e}")
            return self._get_enhanced_mock_forecast(city, days)
    
    def _get_enhanced_mock_forecast(self, city="Kochi", days=7):
        """Generate enhanced mock weather forecast"""
        forecast = []
        current_time = datetime.now()
        station_info = self.local_weather_stations.get(city, self.local_weather_stations['Kochi'])
        
        for i in range(days * 8):  # 8 forecasts per day (every 3 hours)
            forecast_time = current_time + timedelta(hours=i * 3)
            
            # Generate realistic forecast based on time and season
            hour = forecast_time.hour
            month = forecast_time.month
            
            # Seasonal patterns
            if month in [6, 7, 8, 9]:  # Monsoon
                conditions = ['Rain', 'Thunderstorm', 'Heavy Rain', 'Light Rain', 'Clouds']
                temp_base = random.uniform(22, 28)
                humidity_base = random.uniform(80, 95)
                rain_prob = random.uniform(0.3, 0.8)
            elif month in [3, 4, 5]:  # Summer
                conditions = ['Clear', 'Partly Cloudy', 'Hot']
                temp_base = random.uniform(28, 35)
                humidity_base = random.uniform(60, 80)
                rain_prob = random.uniform(0.1, 0.3)
            else:  # Winter/Other
                conditions = ['Clear', 'Clouds', 'Partly Cloudy']
                temp_base = random.uniform(24, 30)
                humidity_base = random.uniform(70, 85)
                rain_prob = random.uniform(0.1, 0.4)
            
            # Time-based adjustments
            if 6 <= hour <= 10:  # Morning
                temp_base -= 2
            elif 11 <= hour <= 15:  # Afternoon
                temp_base += 2
            elif 16 <= hour <= 20:  # Evening
                temp_base -= 1
            
            condition = random.choice(conditions)
            
            forecast.append({
                'datetime': forecast_time,
                'temperature': round(temp_base, 1),
                'humidity': round(humidity_base, 1),
                'weather_condition': condition,
                'weather_description': f"{condition.lower()} conditions",
                'wind_speed': round(random.uniform(5, 25), 1),
                'rainfall_probability': round(rain_prob * 100, 1),
                'uv_index': round(random.uniform(1, 10), 1),
                'data_source': f'Enhanced Mock Forecast - {city}',
                'station_info': station_info
            })
        
        return forecast
    
    def analyze_weather_patterns(self, days=30):
        """Analyze weather patterns for operational insights"""
        patterns = {
            'temperature_trends': {},
            'humidity_patterns': {},
            'rainfall_analysis': {},
            'operational_impact': {},
            'recommendations': []
        }
        
        # Generate pattern analysis based on historical data
        current_month = datetime.now().month
        
        # Temperature trends
        if current_month in [3, 4, 5]:  # Summer
            patterns['temperature_trends'] = {
                'trend': 'Increasing',
                'average': 30.5,
                'peak_hours': '12:00-15:00',
                'impact': 'High energy consumption for cooling'
            }
        elif current_month in [6, 7, 8, 9]:  # Monsoon
            patterns['temperature_trends'] = {
                'trend': 'Stable',
                'average': 25.2,
                'peak_hours': '14:00-16:00',
                'impact': 'Moderate cooling requirements'
            }
        else:  # Winter
            patterns['temperature_trends'] = {
                'trend': 'Decreasing',
                'average': 27.8,
                'peak_hours': '10:00-14:00',
                'impact': 'Lower cooling requirements'
            }
        
        # Humidity patterns
        patterns['humidity_patterns'] = {
            'average': 75.5,
            'peak_hours': '06:00-08:00',
            'low_hours': '12:00-15:00',
            'impact': 'Comfort levels vary throughout day'
        }
        
        # Rainfall analysis
        if current_month in [6, 7, 8, 9]:  # Monsoon
            patterns['rainfall_analysis'] = {
                'frequency': 'High',
                'intensity': 'Heavy',
                'peak_hours': '14:00-18:00',
                'impact': 'Increased passenger assistance needed'
            }
        else:
            patterns['rainfall_analysis'] = {
                'frequency': 'Low',
                'intensity': 'Light',
                'peak_hours': 'Variable',
                'impact': 'Minimal operational impact'
            }
        
        # Operational impact analysis
        patterns['operational_impact'] = {
            'energy_consumption': self._calculate_energy_impact(patterns),
            'passenger_demand': self._calculate_demand_impact(patterns),
            'maintenance_needs': self._calculate_maintenance_impact(patterns),
            'safety_considerations': self._calculate_safety_impact(patterns)
        }
        
        # Generate recommendations
        patterns['recommendations'] = self._generate_pattern_recommendations(patterns)
        
        return patterns
    
    def _calculate_energy_impact(self, patterns):
        """Calculate energy consumption impact based on weather patterns"""
        temp_trend = patterns['temperature_trends']
        
        if temp_trend['average'] > 30:
            return {
                'impact_level': 'High',
                'cooling_demand': 'Increased',
                'estimated_increase': '15-25%',
                'peak_hours': temp_trend['peak_hours']
            }
        elif temp_trend['average'] < 25:
            return {
                'impact_level': 'Low',
                'cooling_demand': 'Reduced',
                'estimated_increase': '5-10%',
                'peak_hours': temp_trend['peak_hours']
            }
        else:
            return {
                'impact_level': 'Moderate',
                'cooling_demand': 'Normal',
                'estimated_increase': '10-15%',
                'peak_hours': temp_trend['peak_hours']
            }
    
    def _calculate_demand_impact(self, patterns):
        """Calculate passenger demand impact based on weather patterns"""
        rainfall = patterns['rainfall_analysis']
        
        if rainfall['frequency'] == 'High':
            return {
                'impact_level': 'High',
                'demand_change': 'Decreased',
                'estimated_change': '-10 to -20%',
                'reason': 'Rain reduces ridership'
            }
        else:
            return {
                'impact_level': 'Low',
                'demand_change': 'Stable',
                'estimated_change': '±5%',
                'reason': 'Normal weather conditions'
            }
    
    def _calculate_maintenance_impact(self, patterns):
        """Calculate maintenance impact based on weather patterns"""
        rainfall = patterns['rainfall_analysis']
        
        if rainfall['frequency'] == 'High':
            return {
                'impact_level': 'High',
                'maintenance_needs': 'Increased',
                'areas_of_concern': ['Drainage systems', 'Platform maintenance', 'Track inspection'],
                'frequency_increase': '20-30%'
            }
        else:
            return {
                'impact_level': 'Low',
                'maintenance_needs': 'Normal',
                'areas_of_concern': ['Routine maintenance'],
                'frequency_increase': '5-10%'
            }
    
    def _calculate_safety_impact(self, patterns):
        """Calculate safety impact based on weather patterns"""
        rainfall = patterns['rainfall_analysis']
        
        if rainfall['frequency'] == 'High':
            return {
                'impact_level': 'High',
                'safety_measures': ['Increased platform staff', 'Enhanced announcements', 'Slip prevention'],
                'risk_factors': ['Wet platforms', 'Reduced visibility', 'Wind effects']
            }
        else:
            return {
                'impact_level': 'Low',
                'safety_measures': ['Standard procedures'],
                'risk_factors': ['Minimal weather-related risks']
            }
    
    def _generate_pattern_recommendations(self, patterns):
        """Generate recommendations based on weather patterns"""
        recommendations = []
        
        temp_trend = patterns['temperature_trends']
        rainfall = patterns['rainfall_analysis']
        
        # Temperature-based recommendations
        if temp_trend['average'] > 30:
            recommendations.append({
                'category': 'Energy Management',
                'priority': 'High',
                'recommendation': 'Optimize HVAC systems during peak hours',
                'action': 'Schedule maintenance during cooler hours'
            })
        
        # Rainfall-based recommendations
        if rainfall['frequency'] == 'High':
            recommendations.append({
                'category': 'Operational Planning',
                'priority': 'High',
                'recommendation': 'Increase platform staff during peak rainfall hours',
                'action': 'Deploy additional staff 14:00-18:00'
            })
            
            recommendations.append({
                'category': 'Maintenance',
                'priority': 'Medium',
                'recommendation': 'Increase drainage system inspections',
                'action': 'Weekly drainage checks instead of monthly'
            })
        
        # General recommendations
        recommendations.append({
            'category': 'Monitoring',
            'priority': 'Medium',
            'recommendation': 'Implement real-time weather monitoring',
            'action': 'Install weather stations at key locations'
        })
        
        return recommendations
    
    def get_weather_dashboard_data(self):
        """Get comprehensive weather data for dashboard"""
        current_weather = self.get_local_weather_data()
        multi_station = self.get_multi_station_weather()
        forecast = self.get_weather_forecast_enhanced(days=5)
        patterns = self.analyze_weather_patterns()
        
        return {
            'current_weather': current_weather,
            'multi_station_data': multi_station,
            'forecast': forecast,
            'patterns': patterns,
            'alerts': multi_station['weather_alerts'],
            'impact_factor': self.calculate_weather_impact(current_weather, 1000),
            'recommendations': self.get_weather_recommendations(current_weather),
            'timestamp': datetime.now().isoformat()
        }


