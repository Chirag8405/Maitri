#!/bin/bash

# MAITRI Streamlit Dashboard Launcher
# Properly launches the Streamlit web interface

echo "🚀 Launching MAITRI Dashboard..."

# Check if we're in the MAITRI directory
if [ ! -f "dashboard.py" ]; then
    echo "❌ Please run this script from the MAITRI directory"
    exit 1
fi

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    echo "📦 Activating virtual environment..."
    source venv/bin/activate
fi

# Launch Streamlit dashboard
echo "🌐 Starting web interface..."
echo "Dashboard will be available at: http://localhost:8501"
echo "Press Ctrl+C to stop the server"
echo ""

streamlit run dashboard.py --server.address localhost --server.port 8501