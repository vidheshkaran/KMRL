@echo off
title KMRL AI - Launching System...
color 0A

echo.
echo  ██╗  ██╗███╗   ███╗██████╗ ██╗         █████╗ ██╗
echo  ██║ ██╔╝████╗ ████║██╔══██╗██║        ██╔══██╗██║
echo  █████╔╝ ██╔████╔██║██████╔╝██║        ███████║██║
echo  ██╔═██╗ ██║╚██╔╝██║██╔══██╗██║        ██╔══██║██║
echo  ██║  ██╗██║ ╚═╝ ██║██║  ██║███████╗   ██║  ██║██║
echo  ╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚══════╝   ╚═╝  ╚═╝╚═╝
echo.
echo  🚇 KMRL AI Induction Planning Platform
echo  ======================================
echo.

REM Check if Python is installed
echo [1/4] Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    echo    Download from: https://www.python.org/downloads/
    pause
    exit /b 1
)
echo ✅ Python is installed

REM Check if we're in the right directory
echo [2/4] Checking files...
if not exist "main.py" (
    echo ❌ main.py not found. Please run this from backend/app directory.
    pause
    exit /b 1
)
echo ✅ All files found

REM Kill any existing Python processes
echo [3/4] Preparing system...
taskkill /F /IM python.exe >nul 2>&1
echo ✅ System prepared

REM Start the server
echo [4/4] Starting KMRL AI Backend...
echo.
echo 🚀 Server starting on: http://127.0.0.1:8003
echo 📚 API Docs: http://127.0.0.1:8003/docs
echo 🌐 Dashboard: http://127.0.0.1:8003/
echo.
echo ⏳ Please wait while the system initializes...
echo.

REM Start server in background and open browser
start /B python main.py
timeout /t 3 /nobreak >nul

REM Open the website
echo 🌐 Opening KMRL AI Dashboard...
start http://127.0.0.1:8003/

echo.
echo ✅ KMRL AI System is now running!
echo.
echo 📋 Available Features:
echo    • AI-Powered Fleet Management
echo    • Predictive Maintenance Analytics  
echo    • ML Branding & Revenue Management
echo    • Real-time Train Tracking
echo    • Energy Optimization
echo    • Weather Integration
echo    • IoT Sensor Management
echo.
echo 💡 TIP: Click on "Branding" in the sidebar to see the ML dashboard!
echo.
echo Press any key to stop the server and exit...
pause >nul

REM Stop the server
echo.
echo 🛑 Stopping KMRL AI System...
taskkill /F /IM python.exe >nul 2>&1
echo ✅ System stopped. Goodbye!
timeout /t 2 /nobreak >nul
