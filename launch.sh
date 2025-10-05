#!/bin/bash

# MAITRI Launcher Script
# Quick launcher for MAITRI - AI Assistant for Astronaut Well-being

echo "🚀 MAITRI - AI Assistant for Astronaut Well-being"
echo "=================================================="

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if we're in the right directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the MAITRI directory"
    exit 1
fi

# Function to show menu
show_menu() {
    echo ""
    echo "Select an option:"
    echo "1) 🖥️  Launch Web Dashboard"
    echo "2) 📸 Single Emotion Analysis"
    echo "3) 🔄 Continuous Monitoring"
    echo "4) 🎭 Run Demo"
    echo "5) ⚙️  Setup/Install Dependencies"
    echo "6) 📊 View Logs"
    echo "7) ❓ Help"
    echo "8) 🚪 Exit"
    echo ""
    read -p "Enter your choice (1-8): " choice
}

# Function to launch dashboard
launch_dashboard() {
    echo "🚀 Starting MAITRI Dashboard..."
    echo "Dashboard will be available at http://localhost:8501"
    echo "Press Ctrl+C to stop"
    python3 main.py --mode dashboard
}

# Function to run single analysis
single_analysis() {
    echo "📸 Running single emotion analysis..."
    python3 main.py --mode single
}

# Function to run continuous monitoring
continuous_monitoring() {
    echo ""
    read -p "Enter monitoring duration in minutes (default: 60): " duration
    if [ -z "$duration" ]; then
        duration=60
    fi
    
    echo "🔄 Starting continuous monitoring for $duration minutes..."
    echo "Press Ctrl+C to stop early"
    python3 main.py --mode continuous --duration $duration
}

# Function to run demo
run_demo() {
    echo ""
    echo "Demo options:"
    echo "1) ⚡ Quick Demo (2 minutes)"
    echo "2) 🎭 Full Demo (10 minutes)"
    echo "3) 📊 Single Analysis Demo"
    echo "4) 🔄 Monitoring Demo"
    echo "5) ⚠️  Stress Pattern Demo"
    echo ""
    read -p "Choose demo type (1-5): " demo_choice
    
    case $demo_choice in
        1) python3 demo.py --mode quick ;;
        2) python3 demo.py --mode full ;;
        3) python3 demo.py --mode single ;;
        4) python3 demo.py --mode monitoring ;;
        5) python3 demo.py --mode stress ;;
        *) echo "Invalid choice" ;;
    esac
}

# Function to setup system
setup_system() {
    echo "⚙️  Running MAITRI setup..."
    python3 setup.py
}

# Function to view logs
view_logs() {
    echo "📊 Available logs:"
    if [ -d "logs" ]; then
        ls -la logs/
        echo ""
        echo "Recent log entries:"
        if [ -f "logs/maitri_$(date +%Y%m%d).log" ]; then
            tail -10 "logs/maitri_$(date +%Y%m%d).log"
        else
            echo "No logs for today yet."
        fi
    else
        echo "No logs directory found. Run a session to generate logs."
    fi
}

# Function to show help
show_help() {
    echo ""
    echo "📖 MAITRI Help"
    echo "=============="
    echo ""
    echo "MAITRI is an AI assistant designed to monitor and support"
    echo "the psychological well-being of astronauts during space missions."
    echo ""
    echo "Key Features:"
    echo "• Facial emotion recognition from camera feed"
    echo "• Voice emotion analysis from microphone"
    echo "• Intelligent emotion fusion and analysis"
    echo "• Empathetic AI responses and recommendations"
    echo "• Stress pattern detection and alerts"
    echo "• Interactive web dashboard interface"
    echo ""
    echo "Quick Start:"
    echo "1. Run setup first if this is your first time"
    echo "2. Use the web dashboard for full interactive experience"
    echo "3. Try the demo to see all capabilities"
    echo ""
    echo "For detailed documentation, see README.md"
    echo ""
    echo "System Requirements:"
    echo "• Python 3.10+"
    echo "• Webcam (recommended)"
    echo "• Microphone (optional)"
    echo ""
}

# Main menu loop
while true; do
    show_menu
    
    case $choice in
        1)
            launch_dashboard
            ;;
        2)
            single_analysis
            ;;
        3)
            continuous_monitoring
            ;;
        4)
            run_demo
            ;;
        5)
            setup_system
            ;;
        6)
            view_logs
            ;;
        7)
            show_help
            ;;
        8)
            echo "👋 Thank you for using MAITRI! Stay safe among the stars! 🚀"
            exit 0
            ;;
        *)
            echo "❌ Invalid choice. Please select 1-8."
            ;;
    esac
    
    echo ""
    read -p "Press Enter to continue..."
done