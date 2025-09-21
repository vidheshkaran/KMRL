@echo off
REM KMRL Backend Startup Script for Frontend Team (Windows)

echo 🚀 Starting KMRL Backend for Frontend Integration
echo ================================================

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed. Please install Python 3.8+ first.
    pause
    exit /b 1
)

REM Check if we're in the right directory
if not exist "main.py" (
    echo ❌ main.py not found. Please run this script from backend/app directory.
    pause
    exit /b 1
)

REM Check if required packages are installed
echo 📦 Checking dependencies...
python -c "import fastapi, pandas, numpy, sklearn" >nul 2>&1
if %errorlevel% neq 0 (
    echo ⚠️  Some dependencies might be missing. Installing basic requirements...
    pip install fastapi uvicorn pandas numpy scikit-learn
)

REM Start the backend
echo 🚀 Starting backend server...
echo 📍 Backend will be available at: http://localhost:8003
echo 📚 API Documentation: http://localhost:8003/docs
echo 🌐 Frontend Example: http://localhost:8003/frontend_example.html
echo.
echo Press Ctrl+C to stop the server
echo ================================================

REM Start with reload for development
uvicorn main:app --host 127.0.0.1 --port 8003 --reload


