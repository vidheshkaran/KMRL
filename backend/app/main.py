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
    background_task = None
    try:
        background_task = asyncio.create_task(produce_updates())
        print("Background update task started")
    except Exception as e:
        print(f"Error starting background task: {e}")
    
    yield
    
    # Shutdown
    try:
        # Cancel the background task
        if background_task and not background_task.done():
            background_task.cancel()
            try:
                await background_task
            except asyncio.CancelledError:
                print("Background task cancelled successfully")
        
        # Close all WebSocket connections gracefully
        await manager.close_all_connections()
        
        # Wait a bit for cleanup
        await asyncio.sleep(0.1)
        
    except Exception as e:
        print(f"Error during shutdown: {e}")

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

# Root route to serve the login page by default
@app.get("/")
async def read_root():
    return FileResponse(os.path.join(frontend_path, "login.html"))

# Route to serve the main dashboard (requires authentication)
@app.get("/dashboard")
async def read_dashboard():
    return FileResponse(os.path.join(frontend_path, "index.html"))

# Data loading functions
import sys
import os
sys.path.append(os.path.dirname(__file__))
from data_loader import load_comprehensive_datasets, load_stations_data, load_trains_data
from optimization_classes import MultiObjectiveOptimizer, PredictiveMaintenanceModel
from station_manager import SmartStationManager
from train_tracker import TrainTracker, TrainStatus, TrainPosition, CollisionDetector, TimetableAnalyzer
from report_generator import ReportGenerator
from realtime_integrator import RealTimeDataIntegrator
from timetable_optimizer import AITimetableOptimizer
from alert_manager import AlertManager
from fleet_analytics import FleetPerformanceAnalytics
from demand_predictor import PassengerDemandPredictor
from energy_optimizer import EnergyConsumptionOptimizer
from weather_integrator import WeatherDataIntegrator
from iot_manager import IoTSensorManager
from utility_functions import UtilityFunctions
from system_integration import SystemIntegrationManager
from connection_manager import ConnectionManager
from api_routes import register_routes
from maximo_integration import MaximoIntegration
from cleaning_manager import CleaningManager
from stabling_optimizer import StablingGeometryOptimizer
from ai_ml_engine import ai_engine

# AI Optimization Data Storage
optimization_results = {
    "last_run": None,
    "status": "idle",
    "results": None,
    "conflicts": [],
    "performance_metrics": {}
}

# Initialize all components
optimizer = MultiObjectiveOptimizer()
predictive_model = PredictiveMaintenanceModel()
data_integrator = RealTimeDataIntegrator()
alert_manager = AlertManager()
fleet_analytics = FleetPerformanceAnalytics()
demand_predictor = PassengerDemandPredictor()
energy_optimizer = EnergyConsumptionOptimizer()
weather_integrator = WeatherDataIntegrator()
iot_sensor_manager = IoTSensorManager()
report_generator = ReportGenerator()
utility_functions = UtilityFunctions()
maximo_integration = MaximoIntegration()
cleaning_manager = CleaningManager()
stabling_optimizer = StablingGeometryOptimizer()

# SystemIntegrationManager class moved to system_integration.py
# Initialize the system manager
system_manager = SystemIntegrationManager(optimizer, predictive_model, data_integrator, alert_manager)

# Load comprehensive datasets
datasets_dir = load_comprehensive_datasets()

# Make datasets_dir globally accessible
globals()['datasets_dir'] = datasets_dir

# Load data from CSV files now that datasets_dir is available
stations = load_stations_data(datasets_dir)
trains = load_trains_data(datasets_dir)

# Initialize station manager with datasets
smart_station_manager = SmartStationManager()
smart_station_manager.initialize_stations(datasets_dir)

# Initialize IoT sensor manager with trains data
iot_sensor_manager.initialize_sensors(trains)

# Initialize train tracker and timetable analyzer
train_tracker = TrainTracker()
timetable_analyzer = TimetableAnalyzer()

# All API endpoints moved to api_routes.py

# WebSocket real-time broadcasting
manager = ConnectionManager()

async def produce_updates():
    """Background task to produce real-time updates"""
    try:
        while True:
            try:
                # Create a safe snapshot of train data
                snapshot = {
                    "trains": [
                        {
                            "id": t.get("id", "unknown"),
                            "station": t.get("location", {}).get("station", "unknown"),
                            "eta": t.get("location", {}).get("eta", "unknown")
                        } 
                        for t in trains if isinstance(t, dict)
                    ],
                    "timestamp": datetime.now().isoformat()
                }
                await manager.broadcast(snapshot)
            except Exception as e:
                print(f"Error in produce_updates: {e}")
            await asyncio.sleep(5)
    except asyncio.CancelledError:
        print("Background update task cancelled")
    except Exception as e:
        print(f"Fatal error in produce_updates: {e}")

# Startup event moved to lifespan context manager

@app.websocket("/ws/tracking")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time tracking updates"""
    try:
        await manager.connect(websocket)
        print(f"WebSocket connection established: {websocket.client}")
        
        try:
            while True:
                # Keep connection alive by receiving messages
                data = await websocket.receive_text()
                print(f"Received WebSocket message: {data}")
                
                # Echo back or process the message
                await websocket.send_text(f"Echo: {data}")
                
        except WebSocketDisconnect:
            print(f"WebSocket disconnected: {websocket.client}")
            manager.disconnect(websocket)
        except Exception as e:
            print(f"WebSocket error: {e}")
            manager.disconnect(websocket)
            
    except Exception as e:
        print(f"WebSocket connection error: {e}")
        try:
            if websocket.client_state.name != "DISCONNECTED":
                await websocket.close()
        except:
            pass

# Register all API routes
register_routes(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8003)