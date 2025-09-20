
import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import json
import os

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
