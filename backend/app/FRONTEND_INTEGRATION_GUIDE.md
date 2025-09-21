# 🚀 Frontend Integration Guide - KMRL Backend

## 📋 Overview
This backend provides a complete API for a Metro Rail Management System with AI-powered optimization, real-time tracking, and comprehensive analytics.

## 🏗️ Architecture

### Main Application Structure
```
backend/app/
├── main.py (144 lines) - Main FastAPI application
├── api_routes.py (2,592 lines) - All API endpoints
├── data_loader.py - CSV data loading functions
├── datasets/ - 9 CSV files with real data
└── [11 specialized modules] - Each handling specific functionality
```

### Key Components
- **FastAPI Application** - Modern Python web framework
- **WebSocket Support** - Real-time train tracking updates
- **CORS Enabled** - Ready for frontend integration
- **Static File Serving** - Frontend assets support
- **88 API Endpoints** - Complete functionality coverage

## 🚀 Getting Started

### 1. Start the Backend
```bash
cd backend/app
python main.py
```
**Server will run on:** `http://localhost:8000`

### 2. Alternative Start Method
```bash
cd backend/app
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### 3. Verify Backend is Running
- Visit: `http://localhost:8000/docs` (Interactive API documentation)
- Visit: `http://localhost:8000/` (Serves frontend HTML)

## 📡 API Endpoints Overview

### Base URL
```
http://localhost:8000/api/
```

### Main Endpoint Categories

#### 🏠 Dashboard & Metrics
- `GET /api/metrics` - Dashboard metrics and KPIs
- `GET /api/fleet` - Fleet overview and status
- `GET /api/analytics` - System analytics

#### 🚂 Train Management
- `GET /api/tracking/positions` - Real-time train positions
- `GET /api/tracking/train/{trainset_id}` - Specific train details
- `GET /api/tracking/station/{station_name}` - Trains at station
- `POST /api/tracking/start` - Start real-time tracking
- `POST /api/tracking/stop` - Stop tracking

#### 🏢 Station Management
- `GET /api/stations` - All stations list
- `GET /api/stations/summary` - Station summary with health scores
- `GET /api/stations/{station_id}/analytics` - Station-specific analytics
- `POST /api/stations/{station_id}/update-crowd-density` - Update crowd data

#### 🚨 Alerts & Monitoring
- `GET /api/alerts` - Current alerts
- `GET /api/alerts/priority/{priority_level}` - Filtered alerts
- `GET /api/alerts/summary` - Alert summary

#### 🤖 AI Optimization
- `GET /api/optimization/status` - Optimization status
- `POST /api/optimization/run` - Run AI optimization
- `POST /api/optimization/train-induction` - Train induction optimization

#### 📊 Reports & Analytics
- `GET /api/reports/types` - Available report types
- `GET /api/reports/{report_type}` - Generate specific report
- `GET /api/reports/all` - Generate all reports

#### 🔧 Utility Functions
- `GET /api/utils/score/{trainset_id}` - Calculate train scores
- `GET /api/utils/scores/fleet` - Fleet-wide scoring
- `GET /api/utils/scores/top-performers` - Best performing trains

## 🔌 WebSocket Integration

### Real-time Train Tracking
```javascript
// Connect to WebSocket
const ws = new WebSocket('ws://localhost:8000/ws/tracking');

ws.onmessage = function(event) {
    const data = JSON.parse(event.data);
    console.log('Train updates:', data);
    // data.trains contains array of train positions
    // Each train has: {id, station, eta}
};

ws.onopen = function() {
    console.log('Connected to train tracking');
};

ws.onclose = function() {
    console.log('Disconnected from train tracking');
};
```

## 📊 Data Models

### Train Object
```json
{
    "id": "TS001",
    "depot": "Kochi Metro Depot",
    "status": "available",
    "aiScore": 85.5,
    "fitnessExpiry": 30,
    "performance": 92.3,
    "punctuality": 96.8,
    "location": {
        "station": "Central Station",
        "eta": "5 min"
    }
}
```

### Station Object
```json
{
    "id": "STN-001",
    "name": "Central Station",
    "coordinates": {
        "lat": 9.9312,
        "lng": 76.2673
    },
    "dailyPassengers": 25000,
    "platforms": 4,
    "amenities": ["Elevator", "Escalator", "Parking", "Shop", "ATM"]
}
```

### Alert Object
```json
{
    "id": "ALT-001",
    "type": "Critical",
    "message": "Train TS001 requires immediate maintenance",
    "time": "5 minutes ago",
    "train": "TS001",
    "action": "Schedule Maintenance"
}
```

## 🎯 Frontend Integration Examples

### 1. Fetch Dashboard Metrics
```javascript
async function getDashboardMetrics() {
    try {
        const response = await fetch('http://localhost:8000/api/metrics');
        const data = await response.json();
        
        // data.metrics - Array of metric cards
        // data.fleetDistribution - Fleet status distribution
        // data.topPerformers - Top performing trains
        // data.weather - Weather information
        
        return data;
    } catch (error) {
        console.error('Error fetching metrics:', error);
    }
}
```

### 2. Get Real-time Train Positions
```javascript
async function getTrainPositions() {
    try {
        const response = await fetch('http://localhost:8000/api/tracking/positions');
        const data = await response.json();
        
        // data.train_positions - Object with train IDs as keys
        // Each train has position, status, speed, etc.
        
        return data.train_positions;
    } catch (error) {
        console.error('Error fetching train positions:', error);
    }
}
```

### 3. Start AI Optimization
```javascript
async function runOptimization() {
    try {
        const response = await fetch('http://localhost:8000/api/optimization/train-induction', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        const data = await response.json();
        
        // data.recommendations - Array of optimization recommendations
        // data.conflicts - Any conflicts detected
        // data.alerts - Generated alerts
        
        return data;
    } catch (error) {
        console.error('Error running optimization:', error);
    }
}
```

### 4. Update Station Crowd Density
```javascript
async function updateCrowdDensity(stationId, density) {
    try {
        const response = await fetch(`http://localhost:8000/api/stations/${stationId}/update-crowd-density`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ density: density })
        });
        
        const data = await response.json();
        return data;
    } catch (error) {
        console.error('Error updating crowd density:', error);
    }
}
```

## 🎨 Frontend Asset Integration

### Static Files
The backend serves frontend assets from:
```
http://localhost:8000/assets/
```

### Frontend Structure Expected
```
frontend/
├── index.html
└── assets/
    ├── css/
    ├── js/
    └── images/
```

## 🔧 Error Handling

### Standard Error Response
```json
{
    "detail": "Error message description"
}
```

### HTTP Status Codes
- `200` - Success
- `400` - Bad Request (invalid parameters)
- `404` - Not Found (resource doesn't exist)
- `500` - Internal Server Error

### Example Error Handling
```javascript
async function fetchData(endpoint) {
    try {
        const response = await fetch(`http://localhost:8000/api/${endpoint}`);
        
        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Request failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error(`Error fetching ${endpoint}:`, error.message);
        // Handle error in UI
    }
}
```

## 📈 Real-time Updates Flow

### 1. Connect to WebSocket
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/tracking');
```

### 2. Handle Updates
```javascript
ws.onmessage = function(event) {
    const update = JSON.parse(event.data);
    
    // Update train positions on map
    update.trains.forEach(train => {
        updateTrainOnMap(train.id, train.station, train.eta);
    });
    
    // Update dashboard counters
    updateDashboard(update);
};
```

### 3. Start Tracking
```javascript
// Start real-time tracking
await fetch('http://localhost:8000/api/tracking/start', { method: 'POST' });
```

## 🗂️ Available Data

### CSV Datasets (9 files)
- `trainsets_ml_ready.csv` - Main train data (4,845 bytes)
- `metro_stations.csv` - Station information (2,911 bytes)
- `historical_maintenance.csv` - Maintenance history (4,838 bytes)
- `passenger_demand.csv` - Demand patterns (22,661 bytes)
- `train_performance.csv` - Performance metrics (97,393 bytes)
- `station_analytics.csv` - Station analytics (201,252 bytes)
- `advertisement_performance.csv` - Branding data (1,608 bytes)
- `energy_consumption.csv` - Energy data (831 bytes)
- `passenger_demand_data.csv` - Additional demand data (5,591 bytes)

## 🚀 Quick Start Checklist

### For Frontend Team:
- [ ] Backend running on `http://localhost:8000`
- [ ] Test API documentation at `http://localhost:8000/docs`
- [ ] Verify CORS is working (should be enabled)
- [ ] Test WebSocket connection
- [ ] Check static file serving
- [ ] Test key API endpoints

### Key Endpoints to Test First:
1. `GET /api/metrics` - Dashboard data
2. `GET /api/fleet` - Fleet overview
3. `GET /api/stations` - Station list
4. `GET /api/tracking/positions` - Train positions
5. `WebSocket /ws/tracking` - Real-time updates

## 🎯 Frontend Features You Can Build

### Dashboard
- Real-time metrics display
- Fleet status overview
- Top performers showcase
- Weather integration

### Train Tracking
- Live map with train positions
- Station occupancy
- Route visualization
- Delay monitoring

### Station Management
- Station health scores
- Crowd density monitoring
- Facility optimization
- Passenger flow analysis

### AI Optimization
- Run optimization algorithms
- View recommendations
- Handle conflicts
- Performance metrics

### Reports & Analytics
- Generate various reports
- Export to CSV
- Executive summaries
- System health monitoring

## 🔗 Additional Resources

### API Documentation
- Interactive docs: `http://localhost:8000/docs`
- OpenAPI schema: `http://localhost:8000/openapi.json`

### Backend Modules
Each module handles specific functionality:
- `optimization_classes.py` - AI optimization
- `station_manager.py` - Station operations
- `train_tracker.py` - Real-time tracking
- `alert_manager.py` - Alert system
- `fleet_analytics.py` - Performance analytics
- And 6 more specialized modules

## 🆘 Support

### Common Issues:
1. **CORS errors** - Backend has CORS enabled, check frontend requests
2. **WebSocket connection fails** - Ensure backend is running
3. **Data not loading** - Check CSV files in `datasets/` folder
4. **API errors** - Check `http://localhost:8000/docs` for correct parameters

### Debug Mode:
Start backend with reload for development:
```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

---

## 🎉 Ready to Build!

The backend is fully functional with:
- ✅ 88 API endpoints
- ✅ Real-time WebSocket updates
- ✅ Complete data integration
- ✅ AI optimization capabilities
- ✅ Comprehensive error handling
- ✅ Production-ready architecture

**Happy coding! 🚀**

