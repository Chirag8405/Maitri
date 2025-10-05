#!/usr/bin/env python3
"""
MAITRI - AI Assistant for Psychological & Physical Well-Being of Astronauts
Main entry point for the application
"""

import os
import sys
import argparse
import logging
from datetime import datetime
from typing import Dict, Any

from video_emotion import VideoEmotionDetector
from voice_emotion import VoiceEmotionDetector
from fusion_engine import EmotionFusionEngine
from dialogue_engine import DialogueEngine


class MAITRIAssistant:
    """Main MAITRI Assistant class coordinating all components"""
    
    def __init__(self):
        """Initialize MAITRI components"""
        self.setup_logging()
        
        try:
            self.video_detector = VideoEmotionDetector()
            self.voice_detector = VoiceEmotionDetector()
            self.fusion_engine = EmotionFusionEngine()
            self.dialogue_engine = DialogueEngine()
            
            self.logger.info("MAITRI Assistant initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize MAITRI: {e}")
            raise
    
    def setup_logging(self):
        """Setup logging configuration"""
        log_dir = "logs"
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f"maitri_{datetime.now().strftime('%Y%m%d')}.log")
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler(sys.stdout)
            ]
        )
        
        self.logger = logging.getLogger(__name__)
    
    def process_single_analysis(self, video_path: str = None, audio_path: str = None) -> Dict[str, Any]:
        """Process single emotion analysis from video/audio files or live feed"""
        results = {}
        
        try:
            # Analyze video emotion
            if video_path or not video_path:  # Live camera if no path provided
                video_emotion = self.video_detector.detect_emotion(video_path)
                results['video_emotion'] = video_emotion
                self.logger.info(f"Video emotion detected: {video_emotion}")
            
            # Analyze voice emotion
            if audio_path:
                voice_emotion = self.voice_detector.analyze_audio(audio_path)
                results['voice_emotion'] = voice_emotion
                self.logger.info(f"Voice emotion detected: {voice_emotion}")
            
            # Fuse emotions if both are available
            if 'video_emotion' in results and 'voice_emotion' in results:
                fused_emotion = self.fusion_engine.fuse_emotions(
                    results['video_emotion'], 
                    results['voice_emotion']
                )
                results['fused_emotion'] = fused_emotion
                self.logger.info(f"Fused emotion: {fused_emotion}")
            
            # Generate response
            primary_emotion = results.get('fused_emotion', results.get('video_emotion', results.get('voice_emotion')))
            if primary_emotion:
                response = self.dialogue_engine.generate_response(primary_emotion)
                results['response'] = response
                results['recommendations'] = self.dialogue_engine.get_recommendations(primary_emotion)
            
            # Log the session
            self.log_session(results)
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error in emotion analysis: {e}")
            return {"error": str(e)}
    
    def start_continuous_monitoring(self, duration_minutes: int = 60):
        """Start continuous emotion monitoring"""
        self.logger.info(f"Starting continuous monitoring for {duration_minutes} minutes")
        
        import time
        start_time = time.time()
        session_count = 0
        
        while (time.time() - start_time) < (duration_minutes * 60):
            try:
                session_count += 1
                self.logger.info(f"Monitoring session #{session_count}")
                
                # Analyze current state
                results = self.process_single_analysis()
                
                # Display results
                self.display_results(results)
                
                # Check for stress alerts
                self.check_stress_alerts()
                
                # Wait before next analysis (every 30 seconds)
                time.sleep(30)
                
            except KeyboardInterrupt:
                self.logger.info("Monitoring interrupted by user")
                break
            except Exception as e:
                self.logger.error(f"Error in monitoring session: {e}")
                time.sleep(5)  # Short wait before retry
    
    def display_results(self, results: Dict[str, Any]):
        """Display analysis results in a formatted way"""
        print("\n" + "="*60)
        print("🚀 MAITRI - Astronaut Well-being Analysis")
        print("="*60)
        
        if 'error' in results:
            print(f"❌ Error: {results['error']}")
            return
        
        if 'video_emotion' in results:
            emotion = results['video_emotion']
            confidence = emotion.get('confidence', 0) * 100
            print(f"📹 Facial Emotion: {emotion['emotion'].upper()} ({confidence:.1f}% confidence)")
        
        if 'voice_emotion' in results:
            emotion = results['voice_emotion']
            confidence = emotion.get('confidence', 0) * 100
            print(f"🎤 Voice Emotion: {emotion['emotion'].upper()} ({confidence:.1f}% confidence)")
        
        if 'fused_emotion' in results:
            emotion = results['fused_emotion']
            confidence = emotion.get('confidence', 0) * 100
            print(f"🧠 Overall State: {emotion['emotion'].upper()} ({confidence:.1f}% confidence)")
        
        if 'response' in results:
            print(f"\n💬 MAITRI Response:")
            print(f"   {results['response']}")
        
        if 'recommendations' in results and results['recommendations']:
            print(f"\n💡 Recommended Activities:")
            for i, rec in enumerate(results['recommendations'], 1):
                print(f"   {i}. {rec}")
        
        print("="*60)
    
    def log_session(self, results: Dict[str, Any]):
        """Log session data for stress pattern analysis"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'session_data': results
        }
        
        log_file = os.path.join('logs', 'emotion_sessions.json')
        
        import json
        try:
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            else:
                logs = []
            
            logs.append(log_entry)
            
            # Keep only last 1000 entries to prevent file from growing too large
            logs = logs[-1000:]
            
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to log session data: {e}")
    
    def check_stress_alerts(self):
        """Check for repeated stress patterns and generate alerts"""
        try:
            log_file = os.path.join('logs', 'emotion_sessions.json')
            if not os.path.exists(log_file):
                return
            
            import json
            with open(log_file, 'r') as f:
                logs = json.load(f)
            
            # Check last 10 sessions for stress patterns
            recent_sessions = logs[-10:]
            stress_emotions = ['angry', 'sad', 'tired', 'stressed']
            stress_count = 0
            
            for session in recent_sessions:
                session_data = session.get('session_data', {})
                primary_emotion = session_data.get('fused_emotion', session_data.get('video_emotion', {}))
                
                if primary_emotion and primary_emotion.get('emotion', '').lower() in stress_emotions:
                    stress_count += 1
            
            # Alert if 70% of recent sessions show stress
            if stress_count >= 7:
                alert_msg = "⚠️  STRESS ALERT: Consistent negative emotional patterns detected. Consider contacting mission support."
                print(f"\n{alert_msg}")
                self.logger.warning(f"Stress alert triggered: {stress_count}/10 recent sessions show distress")
                
        except Exception as e:
            self.logger.error(f"Error checking stress alerts: {e}")


def main():
    """Main function to run MAITRI Assistant"""
    parser = argparse.ArgumentParser(description="MAITRI - AI Assistant for Astronaut Well-being")
    parser.add_argument('--mode', choices=['single', 'continuous', 'dashboard'], 
                       default='single', help='Operation mode')
    parser.add_argument('--video', help='Path to video file for analysis')
    parser.add_argument('--audio', help='Path to audio file for analysis')
    parser.add_argument('--duration', type=int, default=60, 
                       help='Duration for continuous monitoring (minutes)')
    
    args = parser.parse_args()
    
    try:
        assistant = MAITRIAssistant()
        
        if args.mode == 'single':
            print("🚀 Starting single emotion analysis...")
            results = assistant.process_single_analysis(args.video, args.audio)
            assistant.display_results(results)
            
        elif args.mode == 'continuous':
            print("🚀 Starting continuous monitoring...")
            assistant.start_continuous_monitoring(args.duration)
            
        elif args.mode == 'dashboard':
            print("🚀 Starting web dashboard...")
            # Import here to avoid dependency if not using dashboard
            from dashboard import run_dashboard
            run_dashboard()
            
    except KeyboardInterrupt:
        print("\n👋 MAITRI Assistant shutdown by user")
    except Exception as e:
        print(f"❌ Error running MAITRI: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()