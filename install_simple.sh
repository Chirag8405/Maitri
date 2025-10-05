#!/bin/bash

# MAITRI Simple Setup for Arch Linux
# Installs packages in user directory (no virtual environment needed)

echo "🚀 MAITRI Simple Setup for Arch Linux"
echo "====================================="
echo "Installing packages in user directory (--user flag)"
echo ""

# Check if we're in the MAITRI directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the MAITRI directory"
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "🐍 Python version: $python_version"

if [[ $(python3 -c "import sys; print(sys.version_info >= (3, 10))") == "False" ]]; then
    echo "❌ Python 3.10+ required. Current: $python_version"
    exit 1
fi

echo "✅ Python version compatible"

# Create directories
echo "📁 Creating directories..."
mkdir -p logs data models

# Install packages with --user flag (Arch Linux recommended approach)
echo "📦 Installing Python packages in user directory..."
echo "This may take a few minutes..."
echo ""

# Install core packages first
echo "📦 Installing core packages..."
pip3 install --user "numpy>=1.21.0,<2.0.0" "Pillow>=9.0.0" "python-dateutil>=2.8.0" "pytz>=2022.0"

echo "📦 Installing scientific packages..."
pip3 install --user "scipy>=1.9.0" "scikit-learn>=1.3.0" "pandas>=1.5.0"

echo "📦 Installing visualization packages..."
pip3 install --user "matplotlib>=3.6.0" "seaborn>=0.11.0" "plotly>=5.0.0"

echo "📦 Installing computer vision..."
pip3 install --user "opencv-python>=4.8.0,<5.0.0"

echo "📦 Installing audio packages..."
pip3 install --user "soundfile>=0.12.0" "librosa>=0.10.0,<1.0.0" "numba>=0.56.0" "resampy>=0.4.0"

# Try optional audio device support
echo "📦 Installing optional audio support..."
pip3 install --user "sounddevice>=0.4.0" 2>/dev/null || echo "⚠️  sounddevice skipped (optional)"

echo "📦 Installing web interface..."
pip3 install --user "streamlit>=1.28.0"

# Try AI packages (optional)
echo "📦 Installing AI packages (optional, may take longer)..."
pip3 install --user "tensorflow>=2.13.0,<3.0.0" 2>/dev/null || echo "⚠️  TensorFlow skipped (will use fallback)"
pip3 install --user "deepface>=0.0.79" 2>/dev/null || echo "⚠️  DeepFace skipped (will use basic detection)"

echo ""
echo "🧪 Testing installation..."

# Test imports
python3 << 'EOF'
import sys
failed_imports = []
optional_failed = []

# Core modules (required)
core_modules = [
    ('opencv-python', 'cv2'),
    ('numpy', 'numpy'),
    ('streamlit', 'streamlit'), 
    ('pandas', 'pandas'),
    ('plotly', 'plotly'),
    ('librosa', 'librosa'),
    ('matplotlib', 'matplotlib'),
    ('scipy', 'scipy'),
    ('sklearn', 'sklearn')
]

# Optional modules
optional_modules = [
    ('deepface', 'deepface'),
    ('tensorflow', 'tensorflow'),
    ('sounddevice', 'sounddevice')
]

print("Testing core modules...")
for package_name, module_name in core_modules:
    try:
        __import__(module_name)
        print(f"✅ {package_name}")
    except ImportError:
        print(f"❌ {package_name}")
        failed_imports.append(package_name)

print("\nTesting optional modules...")
for package_name, module_name in optional_modules:
    try:
        __import__(module_name)
        print(f"✅ {package_name} (optional)")
    except ImportError:
        print(f"⚠️  {package_name} (optional - will use fallback)")
        optional_failed.append(package_name)

print(f"\nSummary:")
print(f"✅ Core modules working: {len(core_modules) - len(failed_imports)}/{len(core_modules)}")
print(f"✅ Optional modules working: {len(optional_modules) - len(optional_failed)}/{len(optional_modules)}")

if failed_imports:
    print(f"\n❌ Critical failures: {', '.join(failed_imports)}")
    print("Please install missing packages manually:")
    for pkg in failed_imports:
        print(f"   pip3 install --user {pkg}")
    sys.exit(1)
else:
    print("\n🎉 Installation successful!")
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 MAITRI setup completed successfully!"
    echo "======================================"
    echo ""
    echo "💡 Usage:"
    echo "   python3 main.py --mode dashboard    # Web interface"
    echo "   python3 main.py --mode single       # Single analysis"
    echo "   python3 demo.py --mode quick        # Quick demo"
    echo "   ./launch.sh                         # Interactive menu"
    echo ""
    echo "🌐 Web interface will be at: http://localhost:8501"
    echo ""
    echo "🚀 MAITRI is ready for space missions!"
else
    echo ""
    echo "❌ Installation had some issues."
    echo "💡 Try installing missing packages manually with:"
    echo "   pip3 install --user package_name"
fi