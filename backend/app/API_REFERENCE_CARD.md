# 🚀 Quick API Reference Card

## Base URL: `http://localhost:8000/api/`

### 🏠 Dashboard & Core
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/metrics` | GET | Dashboard metrics & KPIs |
| `/fleet` | GET | Fleet overview |
| `/stations` | GET | Station list |
| `/analytics` | GET | System analytics |

### 🚂 Train Tracking
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/tracking/positions` | GET | Real-time train positions |
| `/tracking/train/{id}` | GET | Specific train details |
| `/tracking/station/{name}` | GET | Trains at station |
| `/tracking/start` | POST | Start tracking |
| `/tracking/stop` | POST | Stop tracking |
| `/tracking/live-map-data` | GET | Map data for visualization |

### 🏢 Station Management
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/stations/summary` | GET | Station health summary |
| `/stations/{id}/analytics` | GET | Station analytics |
| `/stations/{id}/update-crowd-density` | POST | Update crowd data |
| `/stations/{id}/predict-crowd` | GET | Predict crowd density |

### 🚨 Alerts & Monitoring
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/alerts` | GET | Current alerts |
| `/alerts/priority/{level}` | GET | Filtered alerts |
| `/alerts/summary` | GET | Alert summary |
| `/alerts/check` | GET | Check all alerts |

### 🤖 AI Optimization
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/optimization/status` | GET | Optimization status |
| `/optimization/run` | POST | Run AI optimization |
| `/optimization/train-induction` | POST | Train induction optimization |
| `/optimization/trends` | GET | Historical trends |

### 📊 Reports & Analytics
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/reports/types` | GET | Available report types |
| `/reports/{type}` | GET | Generate specific report |
| `/reports/all` | GET | Generate all reports |
| `/reports/{type}/export` | POST | Export to CSV |

### 🔧 Utility Functions
| Endpoint | Method | Description |
|----------|--------|-------------|
| `/utils/score/{id}` | GET | Calculate train score |
| `/utils/scores/fleet` | GET | Fleet-wide scoring |
| `/utils/scores/top-performers` | GET | Best performers |
| `/utils/scores/underperformers` | GET | Need attention |

### 🌐 WebSocket
| Endpoint | Type | Description |
|----------|------|-------------|
| `/ws/tracking` | WebSocket | Real-time train updates |

## 📊 Key Data Models

### Train Object
```json
{
    "id": "TS001",
    "status": "available",
    "aiScore": 85.5,
    "location": {"station": "Central", "eta": "5 min"}
}
```

### Station Object
```json
{
    "id": "STN-001",
    "name": "Central Station",
    "coordinates": {"lat": 9.9312, "lng": 76.2673},
    "dailyPassengers": 25000
}
```

### Alert Object
```json
{
    "id": "ALT-001",
    "type": "Critical",
    "message": "Maintenance required",
    "time": "5 minutes ago"
}
```

## 🚀 Quick Start Examples

### Fetch Dashboard Data
```javascript
const metrics = await fetch('http://localhost:8000/api/metrics').then(r => r.json());
```

### Get Train Positions
```javascript
const positions = await fetch('http://localhost:8000/api/tracking/positions').then(r => r.json());
```

### WebSocket Connection
```javascript
const ws = new WebSocket('ws://localhost:8000/ws/tracking');
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);
    // Handle real-time updates
};
```

### Run Optimization
```javascript
const result = await fetch('http://localhost:8000/api/optimization/train-induction', {
    method: 'POST'
}).then(r => r.json());
```

## 🎯 Frontend Integration Points

### Static Files
- Frontend assets: `http://localhost:8000/assets/`
- Main HTML: `http://localhost:8000/`

### API Documentation
- Interactive docs: `http://localhost:8000/docs`
- OpenAPI schema: `http://localhost:8000/openapi.json`

### Error Handling
- Standard error: `{"detail": "Error message"}`
- Status codes: 200, 400, 404, 500

---

**🎉 Ready to build amazing frontend experiences!**

