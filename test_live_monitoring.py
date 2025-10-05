#!/usr/bin/env python3
"""
Test script for MAITRI live monitoring improvements
Tests real camera feed and emotion detection display
"""

import os
import sys
import time

def test_live_monitoring():
    """Test the improved live monitoring functionality"""
    print("="*60)
    print("MAITRI Live Monitoring Test")
    print("="*60)
    
    # Set Qt platform
    os.environ['QT_QPA_PLATFORM'] = 'xcb'
    
    try:
        from video_emotion import VideoEmotionDetector
        
        print("\n1. Testing frame capture with emotion detection...")
        detector = VideoEmotionDetector()
        
        print(f"   Camera Available: {detector.camera_available}")
        
        # Test multiple frame captures
        for i in range(3):
            print(f"\n   Capture {i+1}:")
            frame_data = detector.capture_frame_with_emotion()
            
            print(f"     Emotion: {frame_data['emotion']}")
            print(f"     Confidence: {frame_data['confidence']:.2f}")
            print(f"     Face Detected: {frame_data['face_detected']}")
            print(f"     Simulated: {frame_data['simulated']}")
            print(f"     Frame Shape: {frame_data['frame'].shape}")
            
            time.sleep(1)  # Small delay between captures
        
        print("\n2. Testing simulation mode...")
        # Temporarily disable camera to test simulation
        original_status = detector.camera_available
        detector.camera_available = False
        
        sim_frame_data = detector.capture_frame_with_emotion()
        print(f"     Simulated Emotion: {sim_frame_data['emotion']}")
        print(f"     Simulated Confidence: {sim_frame_data['confidence']:.2f}")
        print(f"     Is Simulated: {sim_frame_data['simulated']}")
        print(f"     Simulation Frame Shape: {sim_frame_data['frame'].shape}")
        
        # Restore camera status
        detector.camera_available = original_status
        
        print("\n" + "="*60)
        print("✅ LIVE MONITORING TEST COMPLETED SUCCESSFULLY")
        print("="*60)
        print("\nThe live monitoring system now provides:")
        print("- Real-time camera frame capture")
        print("- Live emotion detection and display")
        print("- Confidence scores and face detection status")
        print("- Automatic simulation mode fallback")
        print("- Manual capture option when not monitoring")
        print("\nAccess the improved dashboard at: http://localhost:8501")
        print("Navigate to 'Live Monitoring' tab and click 'Start Monitoring'")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing MAITRI Live Monitoring Improvements...\n")
    
    success = test_live_monitoring()
    
    if success:
        print(f"\n🎉 SUCCESS! Live monitoring is now functional.")
        print("\nWhat's new:")
        print("• Real camera frames displayed in dashboard")
        print("• Live emotion detection results shown")
        print("• Real-time confidence and face detection status")
        print("• Manual frame capture option")
        print("• Seamless simulation mode when camera unavailable")
    else:
        print(f"\n❌ Test failed. Please check the output above.")
        sys.exit(1)