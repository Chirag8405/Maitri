#!/usr/bin/env python3
"""
Demo script for MAITRI - AI Assistant for Astronaut Well-being
Demonstrates system capabilities with simulated scenarios
"""

import time
import json
import random
from datetime import datetime
from typing import Dict, Any, List

from video_emotion import VideoEmotionDetector
from voice_emotion import VoiceEmotionDetector
from fusion_engine import EmotionFusionEngine
from dialogue_engine import DialogueEngine


class MAITRIDemo:
    """Demo scenarios for MAITRI system"""
    
    def __init__(self):
        """Initialize demo components"""
        print("🚀 Initializing MAITRI Demo System...")
        
        self.video_detector = VideoEmotionDetector()
        self.voice_detector = VoiceEmotionDetector()
        self.fusion_engine = EmotionFusionEngine()
        self.dialogue_engine = DialogueEngine()
        
        print("✅ All components loaded successfully!\n")
    
    def simulate_emotion_data(self, emotion: str, confidence: float = None) -> Dict[str, Any]:
        """Simulate emotion detection data for demo purposes"""
        if confidence is None:
            confidence = random.uniform(0.6, 0.9)
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'timestamp': time.time(),
            'simulated': True
        }
    
    def demo_single_analysis(self):
        """Demo single emotion analysis workflow"""
        print("🔍 Demo: Single Emotion Analysis")
        print("="*50)
        
        # Simulate different emotion scenarios
        scenarios = [
            ("happy", "calm", "Astronaut in positive state"),
            ("stressed", "anxious", "High-pressure mission phase"),
            ("sad", "neutral", "Potential homesickness episode"),
            ("neutral", "calm", "Routine operational state")
        ]
        
        for video_emotion, voice_emotion, description in scenarios:
            print(f"\n📋 Scenario: {description}")
            print("-" * 30)
            
            # Simulate emotion detection
            video_result = self.simulate_emotion_data(video_emotion)
            voice_result = self.simulate_emotion_data(voice_emotion)
            
            print(f"📹 Video Emotion: {video_result['emotion'].upper()} ({video_result['confidence']:.1%})")
            print(f"🎤 Voice Emotion: {voice_result['emotion'].upper()} ({voice_result['confidence']:.1%})")
            
            # Fuse emotions
            fused_result = self.fusion_engine.fuse_emotions(video_result, voice_result)
            print(f"🧠 Fused Emotion: {fused_result['emotion'].upper()} ({fused_result['confidence']:.1%})")
            
            # Generate AI response
            response = self.dialogue_engine.generate_response(fused_result)
            recommendations = self.dialogue_engine.get_recommendations(fused_result, count=2)
            
            print(f"\n💬 MAITRI Response:")
            print(f"   {response}")
            
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
            
            print("\n" + "="*50)
            time.sleep(2)  # Pause between scenarios
    
    def demo_continuous_monitoring(self, duration_minutes: float = 2.0):
        """Demo continuous emotion monitoring with pattern detection"""
        print(f"\n🔄 Demo: Continuous Monitoring ({duration_minutes} minutes)")
        print("="*60)
        
        emotion_history = []
        start_time = time.time()
        session_count = 0
        
        # Define a pattern that will trigger alerts
        stress_pattern = ["neutral", "frustrated", "stressed", "angry", "stressed", "anxious"]
        pattern_index = 0
        
        while (time.time() - start_time) < (duration_minutes * 60):
            session_count += 1
            print(f"\n📊 Monitoring Session #{session_count}")
            print("-" * 30)
            
            # Use stress pattern for demonstration
            if pattern_index < len(stress_pattern):
                primary_emotion = stress_pattern[pattern_index]
                pattern_index += 1
            else:
                # After pattern, show recovery
                recovery_emotions = ["calm", "neutral", "happy"]
                primary_emotion = random.choice(recovery_emotions)
            
            # Simulate complementary emotions
            emotion_pairs = {
                'stressed': ['anxious', 'frustrated'],
                'angry': ['stressed', 'frustrated'],
                'anxious': ['stressed', 'neutral'],
                'frustrated': ['angry', 'stressed'],
                'calm': ['neutral', 'happy'],
                'neutral': ['calm', 'neutral'],
                'happy': ['calm', 'alert']
            }
            
            secondary_emotions = emotion_pairs.get(primary_emotion, ['neutral'])
            secondary_emotion = random.choice(secondary_emotions)
            
            # Generate simulated results
            video_result = self.simulate_emotion_data(primary_emotion)
            voice_result = self.simulate_emotion_data(secondary_emotion)
            
            fused_result = self.fusion_engine.fuse_emotions(video_result, voice_result)
            
            # Display results
            print(f"📹 Video: {video_result['emotion'].title()}")
            print(f"🎤 Voice: {voice_result['emotion'].title()}")
            print(f"🧠 Overall: {fused_result['emotion'].title()} ({fused_result['confidence']:.1%})")
            
            # Add to history
            emotion_history.append({
                'timestamp': time.time(),
                'emotion': fused_result['emotion'],
                'confidence': fused_result['confidence'],
                'session': session_count
            })
            
            # Check for escalation
            if len(emotion_history) >= 5:
                escalation = self.dialogue_engine.check_escalation_needed(emotion_history)
                if escalation:
                    urgency = escalation['urgency']
                    message = escalation['message']
                    
                    if urgency == 'high':
                        print(f"\n🚨 URGENT ALERT: {message}")
                    elif urgency == 'medium':
                        print(f"\n⚠️  WARNING: {message}")
                    else:
                        print(f"\n💡 NOTICE: {message}")
            
            # Generate response for current state
            response = self.dialogue_engine.generate_response(fused_result)
            print(f"💬 MAITRI: {response[:60]}...")
            
            time.sleep(3)  # 3-second intervals for demo
        
        # Final analysis
        print(f"\n📈 Session Summary:")
        print("="*30)
        
        if emotion_history:
            emotions = [entry['emotion'] for entry in emotion_history]
            emotion_counts = {}
            for emotion in emotions:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])
            
            print(f"Total Sessions: {len(emotion_history)}")
            print(f"Dominant Emotion: {dominant_emotion[0].title()} ({dominant_emotion[1]} sessions)")
            print(f"Emotion Distribution: {dict(emotion_counts)}")
            
            # Generate mission report
            report = self.dialogue_engine.generate_mission_report(emotion_history)
            print(f"\n📋 Mission Report Preview:")
            print(report[:300] + "..." if len(report) > 300 else report)
    
    def demo_stress_escalation(self):
        """Demo stress pattern detection and escalation"""
        print("\n⚠️  Demo: Stress Escalation Detection")
        print("="*50)
        
        # Simulate escalating stress pattern
        stress_scenarios = [
            ("frustrated", "Normal work frustration"),
            ("stressed", "Increased pressure"),
            ("angry", "Equipment malfunction"),
            ("stressed", "Continued pressure"),
            ("anxious", "Mounting concerns"),
            ("stressed", "Persistent stress state"),
            ("angry", "Breaking point approached")
        ]
        
        emotion_history = []
        
        for i, (emotion, description) in enumerate(stress_scenarios, 1):
            print(f"\n🎬 Step {i}: {description}")
            print("-" * 25)
            
            # Simulate consistent negative emotions
            video_result = self.simulate_emotion_data(emotion, confidence=0.8)
            voice_result = self.simulate_emotion_data(emotion, confidence=0.75)
            
            fused_result = self.fusion_engine.fuse_emotions(video_result, voice_result)
            
            print(f"Detected State: {fused_result['emotion'].title()} ({fused_result['confidence']:.1%})")
            
            # Add to history
            emotion_entry = {
                'timestamp': time.time(),
                'emotion': fused_result['emotion'],
                'confidence': fused_result['confidence']
            }
            emotion_history.append(emotion_entry)
            
            # Check escalation
            escalation = self.dialogue_engine.check_escalation_needed(emotion_history)
            
            if escalation:
                urgency = escalation['urgency']
                message = escalation['message']
                escalation_type = escalation['type']
                
                print(f"\n🚨 ESCALATION TRIGGERED:")
                print(f"   Type: {escalation_type}")
                print(f"   Urgency: {urgency.upper()}")
                print(f"   Message: {message}")
                
                if escalation.get('contact_mission_control'):
                    print("   🔴 MISSION CONTROL CONTACT RECOMMENDED")
                
                if 'recommendations' in escalation:
                    print("   📋 Immediate Actions:")
                    for rec in escalation['recommendations']:
                        print(f"      • {rec}")
            
            # Generate empathetic response
            response = self.dialogue_engine.generate_response(fused_result)
            recommendations = self.dialogue_engine.get_recommendations(fused_result, count=1)
            
            print(f"\n💬 MAITRI Response: {response}")
            if recommendations:
                print(f"💡 Immediate Recommendation: {recommendations[0]}")
            
            time.sleep(1.5)
    
    def demo_positive_states(self):
        """Demo positive emotional states and encouragement"""
        print("\n😊 Demo: Positive Emotional States")
        print("="*50)
        
        positive_scenarios = [
            ("happy", "calm", "Successful mission milestone"),
            ("alert", "happy", "Peak performance state"),
            ("calm", "neutral", "Meditative state"),
            ("happy", "alert", "Celebrating achievement")
        ]
        
        for video_emotion, voice_emotion, description in positive_scenarios:
            print(f"\n🌟 Scenario: {description}")
            print("-" * 30)
            
            video_result = self.simulate_emotion_data(video_emotion, confidence=0.85)
            voice_result = self.simulate_emotion_data(voice_emotion, confidence=0.80)
            
            fused_result = self.fusion_engine.fuse_emotions(video_result, voice_result)
            
            print(f"📊 Overall State: {fused_result['emotion'].title()} ({fused_result['confidence']:.1%})")
            
            # Calculate wellness score
            wellness_score = self.calculate_wellness_score(fused_result)
            print(f"🌟 Wellness Score: {wellness_score:.1f}/10")
            
            response = self.dialogue_engine.generate_response(fused_result)
            recommendations = self.dialogue_engine.get_recommendations(fused_result, count=2)
            
            print(f"\n💬 MAITRI: {response}")
            print(f"\n💡 Opportunities:")
            for i, rec in enumerate(recommendations, 1):
                print(f"   {i}. {rec}")
            
            time.sleep(1.5)
    
    def calculate_wellness_score(self, emotion_data: Dict[str, Any]) -> float:
        """Calculate wellness score (simplified version)"""
        emotion = emotion_data.get('emotion', 'neutral')
        confidence = emotion_data.get('confidence', 0.0)
        
        emotion_scores = {
            'happy': 9, 'calm': 8, 'alert': 7, 'neutral': 6,
            'frustrated': 4, 'sad': 3, 'anxious': 3, 'angry': 2, 'stressed': 2
        }
        
        base_score = emotion_scores.get(emotion, 6)
        
        if emotion in ['happy', 'calm', 'alert']:
            wellness_score = base_score + (confidence * 1)
        else:
            wellness_score = base_score - (confidence * 1)
        
        return max(1, min(10, wellness_score))
    
    def demo_fusion_engine_comparison(self):
        """Demo fusion engine with different weight configurations"""
        print("\n⚙️  Demo: Fusion Engine Weight Comparison")
        print("="*60)
        
        # Test scenario: video shows happy, voice shows stressed
        video_emotion = self.simulate_emotion_data("happy", 0.8)
        voice_emotion = self.simulate_emotion_data("stressed", 0.7)
        
        print(f"📹 Video Input: {video_emotion['emotion'].title()} ({video_emotion['confidence']:.1%})")
        print(f"🎤 Voice Input: {voice_emotion['emotion'].title()} ({voice_emotion['confidence']:.1%})")
        print()
        
        # Test different weight configurations
        weight_configs = [
            (0.8, 0.2, "Video-Prioritized"),
            (0.6, 0.4, "Default Balance"), 
            (0.4, 0.6, "Voice-Prioritized"),
            (0.2, 0.8, "Voice-Dominant")
        ]
        
        for video_weight, voice_weight, description in weight_configs:
            # Create temporary fusion engine with different weights
            temp_fusion = EmotionFusionEngine(video_weight, voice_weight)
            
            result = temp_fusion.fuse_emotions(video_emotion, voice_emotion)
            
            print(f"⚖️  {description} (V:{video_weight}, A:{voice_weight}):")
            print(f"   Result: {result['emotion'].title()} ({result['confidence']:.1%})")
            print(f"   Method: {result.get('fusion_method', 'standard')}")
            
        print("\n💡 Analysis: Different weights produce different outcomes when modalities conflict")
    
    def run_full_demo(self):
        """Run the complete MAITRI demo"""
        print("🎭 MAITRI Complete Demonstration")
        print("="*80)
        print("This demo will showcase all major MAITRI capabilities")
        print("Each section demonstrates different aspects of the system\n")
        
        input("Press Enter to start the demo...")
        
        try:
            # Demo 1: Single analysis scenarios
            self.demo_single_analysis()
            
            input("\nPress Enter to continue to continuous monitoring demo...")
            
            # Demo 2: Continuous monitoring
            self.demo_continuous_monitoring(duration_minutes=1.5)
            
            input("\nPress Enter to continue to stress escalation demo...")
            
            # Demo 3: Stress escalation
            self.demo_stress_escalation()
            
            input("\nPress Enter to continue to positive states demo...")
            
            # Demo 4: Positive states
            self.demo_positive_states()
            
            input("\nPress Enter to continue to fusion engine demo...")
            
            # Demo 5: Fusion engine comparison
            self.demo_fusion_engine_comparison()
            
            print("\n🎉 Demo Complete!")
            print("="*50)
            print("✅ All MAITRI capabilities demonstrated successfully")
            print("🚀 Ready for real astronaut psychological support!")
            
        except KeyboardInterrupt:
            print("\n\n⏹️  Demo interrupted by user")
            print("Thank you for exploring MAITRI!")
    
    def quick_demo(self):
        """Run a quick 2-minute demo"""
        print("⚡ MAITRI Quick Demo (2 minutes)")
        print("="*40)
        
        # Quick single analysis
        print("\n1️⃣ Single Analysis:")
        video_result = self.simulate_emotion_data("happy")
        voice_result = self.simulate_emotion_data("calm") 
        fused_result = self.fusion_engine.fuse_emotions(video_result, voice_result)
        
        print(f"   Detected: {fused_result['emotion'].title()} ({fused_result['confidence']:.1%})")
        response = self.dialogue_engine.generate_response(fused_result)
        print(f"   Response: {response[:50]}...")
        
        # Quick stress pattern
        print("\n2️⃣ Stress Pattern Detection:")
        stress_history = []
        for emotion in ["stressed", "angry", "stressed", "anxious"]:
            entry = {'emotion': emotion, 'confidence': 0.8, 'timestamp': time.time()}
            stress_history.append(entry)
        
        escalation = self.dialogue_engine.check_escalation_needed(stress_history)
        if escalation:
            print(f"   🚨 Alert: {escalation['message']}")
        
        print("\n✅ Quick demo complete! Use --mode dashboard for full interface.")


def main():
    """Main demo function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="MAITRI Demo System")
    parser.add_argument('--mode', choices=['full', 'quick', 'single', 'monitoring', 'stress'], 
                       default='quick', help='Demo mode to run')
    
    args = parser.parse_args()
    
    try:
        demo = MAITRIDemo()
        
        if args.mode == 'full':
            demo.run_full_demo()
        elif args.mode == 'single':
            demo.demo_single_analysis()
        elif args.mode == 'monitoring':
            demo.demo_continuous_monitoring()
        elif args.mode == 'stress':
            demo.demo_stress_escalation()
        else:  # quick
            demo.quick_demo()
            
    except KeyboardInterrupt:
        print("\n👋 Demo stopped by user. Thank you for exploring MAITRI!")
    except Exception as e:
        print(f"\n❌ Demo error: {e}")
        print("Please check your installation and try again.")


if __name__ == "__main__":
    main()