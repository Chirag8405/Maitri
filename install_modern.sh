#!/bin/bash

# MAITRI Modern Setup for Arch Linux using uv or manual venv
# Works around externally-managed-environment restrictions

echo "🚀 MAITRI Modern Setup for Arch Linux"
echo "====================================="
echo "This installer works around Arch's externally-managed-environment"
echo ""

# Check if we're in the MAITRI directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the MAITRI directory"
    exit 1
fi

# Check Python version
python_version=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "🐍 Python version: $python_version"

# Create directories
echo "📁 Creating directories..."
mkdir -p logs data models

# Check for modern Python package managers
if command -v uv &> /dev/null; then
    echo "✅ Found uv (modern Python package manager)"
    USE_UV=true
elif command -v pipx &> /dev/null; then
    echo "✅ Found pipx"
    USE_PIPX=true
else
    echo "⚠️  Neither uv nor pipx found"
    USE_MANUAL=true
fi

# Function to create manual venv with system packages
create_manual_venv() {
    echo "🔧 Creating manual virtual environment..."
    
    # Remove existing venv if present
    [ -d "venv" ] && rm -rf venv
    
    # Create basic directory structure
    mkdir -p venv/{bin,lib,include}
    
    # Create a simple activation script that uses --break-system-packages
    cat > venv/bin/activate << 'EOF'
#!/bin/bash
# MAITRI Virtual Environment (Manual)
export VIRTUAL_ENV="/home/chirag/Desktop/SpaceAi/MAITRI/venv"
export PATH="$VIRTUAL_ENV/bin:$PATH"
export PYTHONPATH="$VIRTUAL_ENV/lib/python3.13/site-packages:$PYTHONPATH"
export PIP_BREAK_SYSTEM_PACKAGES=1

# Create alias for pip with break-system-packages
alias pip='pip3 --break-system-packages'
alias python='python3'

echo "🚀 MAITRI environment activated (break-system-packages mode)"
echo "💡 Use 'deactivate' to exit this environment"

deactivate() {
    unset VIRTUAL_ENV
    unset PYTHONPATH
    unset PIP_BREAK_SYSTEM_PACKAGES
    unalias pip 2>/dev/null
    unalias python 2>/dev/null
    export PATH=$(echo $PATH | sed "s|$VIRTUAL_ENV/bin:||")
    unset -f deactivate
    echo "🔄 MAITRI environment deactivated"
}
EOF

    chmod +x venv/bin/activate
    
    # Create site-packages directory
    mkdir -p "venv/lib/python${python_version}/site-packages"
    
    echo "✅ Manual virtual environment created"
    echo "💡 Activate with: source venv/bin/activate"
}

# Method 1: Try using uv (if available)
if [ "$USE_UV" = true ]; then
    echo "🚀 Using uv for installation..."
    
    # Create project with uv
    uv venv venv
    source venv/bin/activate
    
    # Install packages with uv
    echo "📦 Installing packages with uv..."
    uv pip install numpy pandas matplotlib scipy scikit-learn
    uv pip install opencv-python streamlit plotly
    uv pip install librosa soundfile numba resampy
    uv pip install pillow python-dateutil pytz seaborn
    
    # Try optional packages
    uv pip install sounddevice 2>/dev/null || echo "⚠️ sounddevice skipped"
    uv pip install tensorflow 2>/dev/null || echo "⚠️ tensorflow skipped"
    uv pip install deepface 2>/dev/null || echo "⚠️ deepface skipped"

# Method 2: Create manual environment with break-system-packages
else
    echo "🔧 Using manual virtual environment with break-system-packages..."
    
    create_manual_venv
    
    echo "📦 Installing packages..."
    echo "⚠️  Using --break-system-packages (isolated to this project)"
    
    # Install packages with break-system-packages flag
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "numpy>=1.21.0" "pandas>=1.5.0" "matplotlib>=3.6.0" "scipy>=1.9.0" "scikit-learn>=1.3.0"
    
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "opencv-python>=4.8.0" "streamlit>=1.28.0" "plotly>=5.0.0"
    
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "librosa>=0.10.0" "soundfile>=0.12.0" "numba>=0.56.0" "resampy>=0.4.0"
    
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "Pillow>=9.0.0" "python-dateutil>=2.8.0" "pytz>=2022.0" "seaborn>=0.11.0"
    
    # Try optional packages
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "sounddevice>=0.4.0" 2>/dev/null || echo "⚠️ sounddevice skipped"
    
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "tensorflow>=2.13.0" 2>/dev/null || echo "⚠️ tensorflow skipped"
    
    python3 -m pip install --break-system-packages --target "venv/lib/python${python_version}/site-packages" \
        "deepface>=0.0.79" 2>/dev/null || echo "⚠️ deepface skipped"
fi

# Create activation helper script
cat > activate_maitri.sh << 'EOF'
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
EOF

chmod +x activate_maitri.sh

echo ""
echo "🧪 Testing installation..."

# Test the installation
if [ -f "venv/bin/activate" ]; then
    source venv/bin/activate
fi

python3 << 'EOF'
import sys
import os

# Add our target directory to Python path if using manual method
venv_site_packages = f"venv/lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages"
if os.path.exists(venv_site_packages):
    sys.path.insert(0, venv_site_packages)

failed_imports = []
optional_failed = []

# Core modules (required)
core_modules = [
    ('numpy', 'numpy'),
    ('pandas', 'pandas'),
    ('matplotlib', 'matplotlib'),
    ('scipy', 'scipy'),
    ('sklearn', 'sklearn'),
    ('cv2', 'opencv-python'),
    ('streamlit', 'streamlit'),
    ('plotly', 'plotly'),
    ('librosa', 'librosa')
]

# Optional modules
optional_modules = [
    ('deepface', 'deepface'),
    ('tensorflow', 'tensorflow'),
    ('sounddevice', 'sounddevice')
]

print("Testing core modules...")
for module_name, package_name in core_modules:
    try:
        __import__(module_name)
        print(f"✅ {package_name}")
    except ImportError as e:
        print(f"❌ {package_name}: {e}")
        failed_imports.append(package_name)

print("\nTesting optional modules...")
for module_name, package_name in optional_modules:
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
    sys.exit(1)
else:
    print("\n🎉 All core modules working!")
EOF

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 MAITRI setup completed successfully!"
    echo "======================================"
    echo ""
    echo "💡 To use MAITRI:"
    echo "1. Activate environment: source venv/bin/activate"
    echo "   # Or use: ./activate_maitri.sh"
    echo ""
    echo "2. Run MAITRI:"
    echo "   python main.py --mode dashboard    # Web interface"
    echo "   python main.py --mode single       # Single analysis" 
    echo "   python demo.py --mode quick        # Quick demo"
    echo ""
    echo "🌐 Web interface: http://localhost:8501"
    echo "🚀 MAITRI is ready for space missions!"
else
    echo ""
    echo "❌ Installation had issues."
    echo "💡 Try activating the environment and running manually:"
    echo "   source venv/bin/activate"
    echo "   python main.py --help"
fi