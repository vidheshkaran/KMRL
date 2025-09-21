# 🚇 KMRL AI - Quick Start Guide

## 🚀 One-Click Launch

**Simply double-click:** `LAUNCH_KMRL_AI.bat`

This will automatically:
- ✅ Check Python installation
- ✅ Start the backend server
- ✅ Open your web browser
- ✅ Launch the KMRL AI dashboard

## 🌐 Your Dashboard URLs

Once launched, you can access:
- **Main Dashboard:** http://127.0.0.1:8003/
- **API Documentation:** http://127.0.0.1:8003/docs
- **Branding ML Dashboard:** http://127.0.0.1:8003/ (then click "Branding")

## 🎯 Key Features Available

### 🤖 AI-Powered Modules
- **Fleet Status & Performance** - Real-time train monitoring
- **Predictive Maintenance** - ML-powered maintenance scheduling
- **Branding & Revenue** - Advertisement performance analytics
- **Energy Optimization** - Smart energy consumption management
- **Weather Integration** - Weather impact analysis
- **IoT Sensors** - Real-time sensor monitoring

### 📊 Analytics & Reports
- **Real-time Dashboards** with live data
- **ML Performance Metrics** for all modules
- **Exportable Reports** in CSV format
- **Interactive Charts** and visualizations

## 🔧 Manual Start Options

If you prefer manual control:

```bash
# Option 1: Direct Python
python main.py

# Option 2: Using batch file
start_backend.bat

# Option 3: Using uvicorn directly
uvicorn main:app --host 127.0.0.1 --port 8003 --reload
```

## 📱 Navigation Tips

1. **Dashboard** - Overview of all systems
2. **Fleet Status** - Train performance monitoring
3. **Maintenance** - Predictive maintenance analytics
4. **Branding** - ML-powered advertisement management ⭐
5. **Alerts** - System notifications and warnings
6. **Analytics** - Comprehensive data analysis
7. **Maps** - Station network visualization
8. **Timetable** - AI-optimized scheduling
9. **Passenger Demand** - Demand prediction models
10. **Train Tracking** - Real-time train locations
11. **IBM Maximo** - Maintenance system integration
12. **Energy Optimization** - Power consumption analytics
13. **Weather Integration** - Weather impact analysis
14. **IoT Sensors** - Sensor health monitoring
15. **Reports** - System health reports
16. **Utilities** - Fleet scoring and insights

## 🆘 Troubleshooting

**Server won't start?**
- Make sure Python 3.8+ is installed
- Check if port 8003 is available
- Run from the `backend/app` directory

**Branding section shows "API Not Available"?**
- Server might not be running
- Click "Branding" after server is fully started
- Refresh the page

**Need help?**
- Check the API docs at http://127.0.0.1:8003/docs
- All endpoints are documented with examples

## 🎉 You're Ready!

The KMRL AI system is now fully operational with all modules working seamlessly together. Enjoy exploring the AI-powered metro management platform!
