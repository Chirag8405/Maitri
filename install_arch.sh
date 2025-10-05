#!/bin/bash

# MAITRI Quick Setup for Arch Linux and External Package Managers
# Alternative setup for systems with externally managed Python environments

echo "🚀 MAITRI Quick Setup for Arch Linux"
echo "===================================="

# Check if we're in the MAITRI directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the MAITRI directory"
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "🐍 Python version: $python_version"

if [[ $(echo "$python_version < 3.10" | bc -l) -eq 1 ]]; then
    echo "❌ Python 3.10+ required. Current: $python_version"
    exit 1
fi

echo "✅ Python version compatible"

# Create virtual environment
echo "📦 Creating virtual environment..."

if [ -d "venv" ]; then
    echo "⚠️  Virtual environment already exists. Remove it? (y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        rm -rf venv
        echo "🗑️  Removed existing virtual environment"
    fi
fi

if [ ! -d "venv" ]; then
    # Try different venv creation methods
    echo "� Attempting to create virtual environment..."
    
    # Method 1: Standard venv
    python3 -m venv venv --without-pip 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✅ Virtual environment created (without pip)"
        # Install pip manually
        source venv/bin/activate
        python3 -m ensurepip --upgrade 2>/dev/null || curl https://bootstrap.pypa.io/get-pip.py | python3
    else
        # Method 2: Try with system site packages
        echo "🔧 Trying with system site packages..."
        python3 -m venv venv --system-site-packages 2>/dev/null
        if [ $? -eq 0 ]; then
            echo "✅ Virtual environment created (with system packages)"
        else
            # Method 3: Use virtualenv if available
            if command -v virtualenv &> /dev/null; then
                echo "🔧 Using virtualenv..."
                virtualenv venv
                if [ $? -eq 0 ]; then
                    echo "✅ Virtual environment created with virtualenv"
                fi
            else
                echo "❌ Failed to create virtual environment"
                echo "💡 Solutions to try:"
                echo "   1. Install python-pip: sudo pacman -S python-pip"
                echo "   2. Install python-virtualenv: sudo pacman -S python-virtualenv"
                echo "   3. Use pipx instead: sudo pacman -S python-pipx"
                echo "   4. Manual installation with --user flag"
                echo ""
                echo "🔧 Attempting manual installation with --user flag..."
                
                # Fallback: Install packages with --user flag
                echo "📦 Installing packages in user directory..."
                pip3 install --user -r requirements.txt
                
                if [ $? -eq 0 ]; then
                    echo "✅ Packages installed in user directory"
                    echo "💡 MAITRI can now run with: python3 main.py"
                    echo "🎯 No virtual environment needed in this setup"
                    exit 0
                else
                    echo "❌ Installation failed completely"
                    exit 1
                fi
            fi
        fi
    fi
fi

# Activate virtual environment
echo "🔄 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "📦 Upgrading pip..."
pip install --upgrade pip

# Install core dependencies first
echo "📦 Installing core dependencies..."

# Install in order to handle dependencies properly
echo "   Installing numpy..."
pip install "numpy>=1.21.0,<2.0.0"

echo "   Installing basic packages..."
pip install "Pillow>=9.0.0" "python-dateutil>=2.8.0" "pytz>=2022.0"

echo "   Installing scientific packages..."
pip install "scipy>=1.9.0" "scikit-learn>=1.3.0" "pandas>=1.5.0"

echo "   Installing visualization packages..."
pip install "matplotlib>=3.6.0" "seaborn>=0.11.0" "plotly>=5.0.0"

echo "   Installing OpenCV..."
pip install "opencv-python>=4.8.0,<5.0.0"

echo "   Installing audio packages..."
pip install "soundfile>=0.12.0" "librosa>=0.10.0,<1.0.0"

# Try to install optional audio device support
echo "   Installing optional audio support..."
pip install "sounddevice>=0.4.0" || echo "⚠️  sounddevice failed (optional)"

echo "   Installing audio processing..."
pip install "numba>=0.56.0" "resampy>=0.4.0"

echo "   Installing Streamlit..."
pip install "streamlit>=1.28.0"

# Try to install TensorFlow and DeepFace (optional)
echo "   Installing AI packages (optional)..."
pip install "tensorflow>=2.13.0,<3.0.0" || echo "⚠️  TensorFlow failed (will use fallback)"
pip install "deepface>=0.0.79" || echo "⚠️  DeepFace failed (will use basic detection)"

echo "✅ Core installation completed!"

# Create directories
echo "📁 Creating directories..."
mkdir -p logs data models

# Create activation script
echo "📝 Creating activation script..."
cat > activate_maitri.sh << 'EOF'
#!/bin/bash
# MAITRI Virtual Environment Activation Script

echo "🚀 Activating MAITRI Virtual Environment..."

if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated!"
    echo "💡 You can now run: python main.py --mode dashboard"
    echo "🔄 To deactivate later, run: deactivate"
else
    echo "❌ Virtual environment not found. Run install_arch.sh first."
fi
EOF

chmod +x activate_maitri.sh

# Test imports
echo "🧪 Testing core imports..."

python3 << 'EOF'
import sys
failed_imports = []

modules_to_test = [
    ('opencv-python', 'cv2'),
    ('numpy', 'numpy'),
    ('streamlit', 'streamlit'), 
    ('pandas', 'pandas'),
    ('plotly', 'plotly'),
    ('librosa', 'librosa')
]

for package_name, module_name in modules_to_test:
    try:
        __import__(module_name)
        print(f"✅ {package_name} - OK")
    except ImportError:
        print(f"❌ {package_name} - Failed")
        failed_imports.append(package_name)

# Test optional packages
try:
    import deepface
    print("✅ deepface - OK (Advanced emotion detection available)")
except ImportError:
    print("⚠️  deepface - Not available (will use basic emotion detection)")

try:
    import tensorflow as tf
    print("✅ tensorflow - OK")
except ImportError:
    print("⚠️  tensorflow - Not available (will use basic emotion detection)")

if failed_imports:
    print(f"\n❌ Some imports failed: {', '.join(failed_imports)}")
    print("The system will work with reduced functionality.")
    sys.exit(1)
else:
    print("\n✅ All critical modules imported successfully!")
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 MAITRI setup completed successfully!"
    echo "========================================="
    echo ""
    echo "💡 Next steps:"
    echo "1. Activate the virtual environment:"
    echo "   source venv/bin/activate"
    echo "   # Or use: ./activate_maitri.sh"
    echo ""
    echo "2. Run MAITRI:"
    echo "   python main.py --mode dashboard"
    echo "   # Or try the quick demo:"
    echo "   python demo.py --mode quick"
    echo ""
    echo "3. Access the web interface at:"
    echo "   http://localhost:8501"
    echo ""
    echo "🚀 MAITRI is ready for space missions!"
else
    echo ""
    echo "❌ Setup encountered some issues."
    echo "💡 Try running with the virtual environment activated:"
    echo "   source venv/bin/activate"
    echo "   python setup.py"
fi