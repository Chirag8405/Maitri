#!/bin/bash
# MAITRI Activation Script

if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
    echo "🚀 MAITRI environment activated!"
    echo "💡 Run: python main.py --mode dashboard"
    echo "🔄 Deactivate with: deactivate"
else
    echo "❌ Virtual environment not found. Run install_modern.sh first."
fi
