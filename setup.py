#!/usr/bin/env python3
"""
Setup script for MAITRI - AI Assistant for Astronaut Well-being
Handles installation, dependency checking, and initial configuration
"""

import os
import sys
import subprocess
import platform
from pathlib import Path


def print_header():
    """Print setup header"""
    print("🚀" + "="*60 + "🚀")
    print("   MAITRI - AI Assistant for Astronaut Well-being")
    print("   Setup and Installation Script")
    print("🚀" + "="*60 + "🚀")
    print()


def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 10):
        print("❌ Python 3.10+ is required!")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        print("   Please upgrade Python and try again.")
        return False
    
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} - Compatible")
    return True


def create_directories():
    """Create necessary directories"""
    dirs = ['logs', 'data', 'models']
    
    for directory in dirs:
        path = Path(directory)
        path.mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}/")
    
    return True


def install_dependencies():
    """Install Python dependencies with virtual environment support"""
    print("\n📦 Installing Python dependencies...")
    
    try:
        # Check if requirements.txt exists
        if not os.path.exists('requirements.txt'):
            print("❌ requirements.txt not found!")
            return False
        
        # Check if we're in a virtual environment
        in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
        
        if not in_venv:
            print("⚠️  No virtual environment detected!")
            print("📝 Creating virtual environment for MAITRI...")
            
            # Create virtual environment
            venv_path = Path('venv')
            result = subprocess.run([
                sys.executable, '-m', 'venv', str(venv_path)
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Failed to create virtual environment:")
                print(result.stderr)
                print("\n🔧 Manual Setup Required:")
                print("Please run these commands manually:")
                print("  python3 -m venv venv")
                print("  source venv/bin/activate  # On Linux/Mac")
                print("  # venv\\Scripts\\activate  # On Windows")
                print("  pip install -r requirements.txt")
                return False
            
            # Determine pip path for the new virtual environment
            if platform.system() == "Windows":
                pip_path = venv_path / 'Scripts' / 'pip'
                python_path = venv_path / 'Scripts' / 'python'
            else:
                pip_path = venv_path / 'bin' / 'pip'
                python_path = venv_path / 'bin' / 'python'
            
            print("✅ Virtual environment created successfully!")
            print("📦 Installing dependencies in virtual environment...")
            
            # Install requirements in virtual environment
            result = subprocess.run([
                str(pip_path), 'install', '-r', 'requirements.txt'
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Failed to install dependencies in virtual environment:")
                print(result.stderr)
                print("\n🔧 Please try manually:")
                print("  source venv/bin/activate")
                print("  pip install -r requirements.txt")
                return False
            
            print("✅ All Python dependencies installed in virtual environment!")
            print("\n🎯 To activate the environment later, run:")
            print("  source venv/bin/activate  # On Linux/Mac")
            print("  # venv\\Scripts\\activate  # On Windows")
            
            # Update the activation reminder
            create_activation_script()
            
        else:
            print("✅ Virtual environment detected, installing dependencies...")
            
            # Install requirements in current environment
            result = subprocess.run([
                sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'
            ], capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"❌ Failed to install dependencies:")
                print(result.stderr)
                print("\n💡 If you're on Arch Linux or similar, try:")
                print("  pip install --user -r requirements.txt")
                print("  # Or use --break-system-packages (not recommended)")
                return False
            
            print("✅ All Python dependencies installed successfully!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error installing dependencies: {e}")
        return False


def create_activation_script():
    """Create a simple activation script for the virtual environment"""
    try:
        script_content = """#!/bin/bash
# MAITRI Virtual Environment Activation Script

echo "🚀 Activating MAITRI Virtual Environment..."

if [ -d "venv" ]; then
    source venv/bin/activate
    echo "✅ Virtual environment activated!"
    echo "💡 You can now run: python main.py --mode dashboard"
    echo "🔄 To deactivate later, run: deactivate"
else
    echo "❌ Virtual environment not found. Run setup.py first."
fi
"""
        
        with open('activate_maitri.sh', 'w') as f:
            f.write(script_content)
        
        # Make it executable
        os.chmod('activate_maitri.sh', 0o755)
        
        print("✅ Created activation script: activate_maitri.sh")
        
    except Exception as e:
        print(f"⚠️  Could not create activation script: {e}")


def check_system_dependencies():
    """Check system-level dependencies"""
    print("\n🔍 Checking system dependencies...")
    
    # Check for camera
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✅ Camera access - Available")
            cap.release()
        else:
            print("⚠️  Camera access - Not available (will use fallback mode)")
    except ImportError:
        print("⚠️  OpenCV not installed - Camera functions may not work")
    
    # Check for audio
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        if len(devices) > 0:
            print("✅ Audio devices - Available")
        else:
            print("⚠️  Audio devices - Not detected (will use simulation mode)")
    except ImportError:
        print("⚠️  Sounddevice not installed - Microphone functions may not work")
    
    return True


def test_imports():
    """Test critical module imports"""
    print("\n🧪 Testing module imports...")
    
    modules_to_test = [
        ('opencv-python', 'cv2'),
        ('numpy', 'numpy'),
        ('streamlit', 'streamlit'),
        ('pandas', 'pandas'),
        ('plotly', 'plotly'),
        ('librosa', 'librosa')
    ]
    
    failed_imports = []
    
    for package_name, module_name in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {package_name} - OK")
        except ImportError:
            print(f"❌ {package_name} - Failed")
            failed_imports.append(package_name)
    
    # Test DeepFace separately (optional)
    try:
        import deepface
        print("✅ deepface - OK (Advanced emotion detection available)")
    except ImportError:
        print("⚠️  deepface - Not available (will use basic emotion detection)")
    
    if failed_imports:
        print(f"\n❌ Failed imports: {', '.join(failed_imports)}")
        print("Please install missing packages and try again.")
        return False
    
    print("\n✅ All critical modules imported successfully!")
    return True


def create_sample_config():
    """Create sample configuration file"""
    print("\n📝 Creating sample configuration...")
    
    config_content = """{
    "fusion_weights": {
        "video_weight": 0.6,
        "voice_weight": 0.4
    },
    "monitoring_settings": {
        "default_duration_minutes": 60,
        "analysis_interval_seconds": 30,
        "confidence_threshold": 0.3
    },
    "dashboard_settings": {
        "port": 8501,
        "host": "localhost",
        "theme": "light"
    },
    "logging_settings": {
        "log_level": "INFO",
        "max_history_entries": 1000,
        "export_format": "json"
    },
    "alert_thresholds": {
        "stress_pattern_threshold": 0.7,
        "escalation_window_size": 5,
        "wellness_score_minimum": 4.0
    }
}"""
    
    try:
        with open('config.json', 'w') as f:
            f.write(config_content)
        
        print("✅ Sample configuration created: config.json")
        return True
        
    except Exception as e:
        print(f"⚠️  Could not create config file: {e}")
        return False


def run_initial_test():
    """Run initial system test"""
    print("\n🧪 Running initial system test...")
    
    try:
        # Test basic emotion detection components
        print("   Testing video emotion detector...")
        from video_emotion import VideoEmotionDetector
        video_detector = VideoEmotionDetector()
        
        print("   Testing voice emotion detector...")
        from voice_emotion import VoiceEmotionDetector
        voice_detector = VoiceEmotionDetector()
        
        print("   Testing fusion engine...")
        from fusion_engine import EmotionFusionEngine
        fusion_engine = EmotionFusionEngine()
        
        print("   Testing dialogue engine...")
        from dialogue_engine import DialogueEngine
        dialogue_engine = DialogueEngine()
        
        print("✅ All core components initialized successfully!")
        
        # Test basic functionality
        print("   Testing simulated emotion detection...")
        
        # Simulate emotions for testing
        video_emotion = {
            'emotion': 'happy',
            'confidence': 0.8,
            'timestamp': 1234567890
        }
        
        voice_emotion = {
            'emotion': 'calm', 
            'confidence': 0.7,
            'timestamp': 1234567890
        }
        
        # Test fusion
        fused_emotion = fusion_engine.fuse_emotions(video_emotion, voice_emotion)
        print(f"   Fused emotion: {fused_emotion['emotion']} ({fused_emotion['confidence']:.2f})")
        
        # Test dialogue
        response = dialogue_engine.generate_response(fused_emotion)
        print(f"   AI Response: {response[:50]}...")
        
        print("✅ System test completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ System test failed: {e}")
        print("Please check the error messages above and resolve any issues.")
        return False


def print_usage_instructions():
    """Print usage instructions"""
    print("\n🚀 MAITRI is now ready for use!")
    
    # Check if virtual environment was created
    venv_exists = os.path.exists('venv')
    in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)
    
    if venv_exists and not in_venv:
        print("\n⚠️  IMPORTANT: Activate the virtual environment first!")
        print("="*60)
        print("Run this command to activate the virtual environment:")
        print("  source venv/bin/activate")
        print("Or use the provided script:")
        print("  ./activate_maitri.sh")
        print()
    
    print("\nQuick Start Commands:")
    print("="*50)
    
    if venv_exists and not in_venv:
        print("# After activating the virtual environment:")
    
    print("1. Single emotion analysis:")
    print("   python main.py --mode single")
    print()
    print("2. Start web dashboard:")
    print("   python main.py --mode dashboard")
    print("   # Then open http://localhost:8501 in your browser")
    print()
    print("3. Continuous monitoring:")
    print("   python main.py --mode continuous --duration 60")
    print()
    print("4. Run demo:")
    print("   python demo.py --mode quick")
    print()
    print("5. Use launcher (interactive menu):")
    print("   ./launch.sh")
    print()
    print("6. View help:")
    print("   python main.py --help")
    print()
    
    if venv_exists:
        print("💡 Virtual Environment Tips:")
        print("   • Always activate before using: source venv/bin/activate")
        print("   • Deactivate when done: deactivate")
        print("   • Use ./activate_maitri.sh for quick activation")
        print()
    
    print("📚 For detailed documentation, see README.md")
    print("🐛 For troubleshooting, check the logs/ directory")
    print()


def main():
    """Main setup function"""
    print_header()
    
    # Check Python version
    if not check_python_version():
        sys.exit(1)
    
    # Create directories
    if not create_directories():
        print("❌ Failed to create directories")
        sys.exit(1)
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        sys.exit(1)
    
    # Check system dependencies
    check_system_dependencies()
    
    # Test imports
    if not test_imports():
        sys.exit(1)
    
    # Create sample configuration
    create_sample_config()
    
    # Run initial test
    if not run_initial_test():
        sys.exit(1)
    
    # Print usage instructions
    print_usage_instructions()
    
    print("🎉 Setup completed successfully! MAITRI is ready for space missions! 🚀")


if __name__ == "__main__":
    main()