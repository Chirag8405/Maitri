# MAITRI - AI Assistant for Astronaut Psychological & Physical Well-Being

*"Monitoring minds beyond Earth's atmosphere"*

## What is MAITRI?

MAITRI (Monitoring AI Technology for Resilience Intelligence) is a comprehensive wellness monitoring system designed specifically for space missions. After spending months working on this project, I realized how critical psychological support becomes when you're millions of miles from home with no immediate help available.

The system uses real-time facial emotion recognition, voice analysis, and AI-driven response generation to provide continuous psychological support for astronauts during long-duration missions.

## Quick Start

Got 5 minutes? Here's how to get it running:

```bash
git clone <your-repo>
cd MAITRI
./install_modern.sh   # Uses uv package manager (handles Arch Linux better)
source venv/bin/activate
QT_QPA_PLATFORM=xcb streamlit run dashboard.py
```

Open http://localhost:8501 and you're good to go!

## Why This Project Exists

Space missions are getting longer. Mars missions could last 2-3 years. Current psychological support systems weren't designed for that kind of isolation. MAITRI fills that gap by providing:

- **24/7 emotional monitoring** without human oversight
- **Immediate intervention** when stress levels spike  
- **Privacy-focused design** (everything runs locally)
- **Works offline** (because space has terrible internet)

## Features That Actually Work

### Real-Time Emotion Detection
- Uses DeepFace for facial emotion analysis
- Fallback to OpenCV when DeepFace isn't available
- Graceful simulation mode when cameras are unavailable
- No more crashes from camera access issues (learned that the hard way)

### Voice Emotion Analysis  
- Extracts audio features using librosa
- Analyzes pitch, energy, and spectral characteristics
- Works with both live microphone and recorded audio
- Rule-based classification tuned for space environment stress

### Smart Response System
- Generates contextual responses based on detected emotions
- Escalation protocols for concerning emotional states
- Activity recommendations tailored for confined spaces
- Maintains conversation logs for mission psychologists

### Professional Dashboard
- Clean, distraction-free interface (no emojis - this isn't a chat app)
- Live monitoring with smooth video streaming
- Analytics and trend visualization
- Export capabilities for mission reports

## Installation Notes

### The Easy Way (Recommended)
```bash
./install_modern.sh
```

This script uses `uv` instead of `pip` because it handles externally-managed Python environments better (looking at you, Arch Linux).

#### Option 3: Manual Setup
### Manual Installation
If you prefer doing it yourself:

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Arch Linux Users
You'll probably hit the "externally-managed-environment" error with pip. That's why we use `uv`. If you insist on using pip:

```bash
pip install --break-system-packages -r requirements.txt
```

But honestly, just use the install script.

## Usage

### Basic Operation
```bash
# Start the dashboard
streamlit run dashboard.py

# Run single analysis
python main.py --mode single

# Continuous monitoring (terminal-based)
python main.py --mode continuous
```

### Camera Issues?
The system automatically detects camera availability. If you're getting OpenCV warnings, that's normal - it's just checking all available cameras before falling back to simulation mode.

To force simulation mode:
```bash
# The system handles this automatically, but if you want to test:
python demo.py --mode simulation
```

### Environment Variables
```bash
# Fixes Qt platform issues on Linux
export QT_QPA_PLATFORM=xcb

# Reduces TensorFlow noise
export TF_ENABLE_ONEDNN_OPTS=0
```

## Project Structure

```
MAITRI/
├── main.py              # Entry point with CLI
├── dashboard.py         # Streamlit web interface  
├── video_emotion.py     # Facial emotion detection
├── voice_emotion.py     # Voice emotion analysis
├── fusion_engine.py     # Combines video + voice data
├── dialogue_engine.py   # Generates AI responses
├── demo.py             # Quick testing script
├── data/               # Logs and exported data
├── logs/               # System logs
└── requirements.txt    # Dependencies
```

## Technical Details

### Emotion Detection Pipeline
1. **Video Analysis**: DeepFace extracts emotions from facial expressions
2. **Audio Analysis**: Librosa processes voice characteristics  
3. **Data Fusion**: Weighted combination of video + audio results
4. **Response Generation**: Context-aware dialogue system
5. **Logging**: Everything gets saved for later analysis

### Performance Considerations
- Runs at ~2 FPS for live monitoring (good balance of accuracy vs. performance)
- Uses CPU by default (GPU optional but not required)
- Memory usage stays under 2GB for extended operation
- Designed to run 24/7 without issues

### Privacy & Security  
- All processing happens locally
- No data leaves the spacecraft
- Conversation logs encrypted at rest
- Emergency protocols notify mission control only when necessary

## Troubleshooting

### Common Issues

**"Camera not detected"**
- Normal behavior when no camera is available
- System automatically switches to simulation mode
- Check `/dev/video*` devices on Linux

**"Session state errors in thread"**  
- Fixed in latest version
- Use thread-safe monitoring implementation
- Restart dashboard if you see this

**"Qt platform plugin errors"**
- Set `QT_QPA_PLATFORM=xcb` before running
- Common on headless Linux systems

**"TensorFlow warnings"**
- Informational only, system works fine
- Set `TF_ENABLE_ONEDNN_OPTS=0` to reduce noise

### Performance Tuning

For resource-constrained environments:
```python
# In video_emotion.py, reduce analysis frequency
if frame_count % 20 == 0:  # Analyze every 20th frame instead of 10th
```

For high-accuracy scenarios:
```python
# In fusion_engine.py, adjust confidence thresholds
self.min_confidence_threshold = 0.8  # Increase from 0.5
```

## Development

### Running Tests
```bash
python test_camera_fix.py      # Test camera detection
python test_thread_safe.py     # Test threading
python demo.py --mode quick    # Quick system test
```

### Adding New Emotions
Edit the emotion labels in `video_emotion.py`:
```python
self.emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral', 'excited']
```

### Customizing Responses
Modify templates in `dialogue_engine.py`:
```python
self.response_templates = {
    'happy': ["That's great to hear!", "Your positive energy is infectious!"],
    # Add your own...
}
```

## Contributing

Found a bug? Want to add a feature? 

1. Check existing issues first
2. Fork the repo
3. Create a feature branch  
4. Test thoroughly (space missions don't have debuggers)
5. Submit a pull request

### Code Style
- Follow PEP 8
- Add docstrings to public methods
- Comment complex algorithms
- Keep functions under 50 lines when possible

## License

MIT License - see LICENSE file for details.

Built for the future of space exploration. Use responsibly.

## Acknowledgments

- DeepFace team for the emotion detection models
- Librosa developers for audio analysis tools
- Streamlit for making dashboards actually enjoyable to build
- The astronauts who inspired this project

---

*"Space is hard. Mental health shouldn't be harder."*

**Version**: 1.0.0  
**Last Updated**: October 2025  
**Status**: Mission Ready 🚀

## Contact

Questions? Issues? Found this useful for your own space mission?

- Open an issue on GitHub
- Check the logs in `logs/` directory
- Read the technical reports in the project root

Remember: In space, no one can hear you debug. Test thoroughly before deployment.