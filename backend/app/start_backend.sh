#!/bin/bash
# KMRL Backend Startup Script for Frontend Team

echo "🚀 Starting KMRL Backend for Frontend Integration"
echo "================================================"

# Check if Python is installed
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+ first."
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ main.py not found. Please run this script from backend/app directory."
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
python -c "import fastapi, pandas, numpy, sklearn" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "⚠️  Some dependencies might be missing. Installing basic requirements..."
    pip install fastapi uvicorn pandas numpy scikit-learn
fi

# Start the backend
echo "🚀 Starting backend server..."
echo "📍 Backend will be available at: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo "🌐 Frontend Example: http://localhost:8000/frontend_example.html"
echo ""
echo "Press Ctrl+C to stop the server"
echo "================================================"

# Start with reload for development
uvicorn main:app --host 127.0.0.1 --port 8000 --reload

