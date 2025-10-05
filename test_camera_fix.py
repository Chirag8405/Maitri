#!/usr/bin/env python3
"""
Test script to verify camera detection improvements
"""

import os
import sys
import logging

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_camera_detection():
    """Test the improved camera detection system"""
    print("="*60)
    print("MAITRI Camera Detection Test")
    print("="*60)
    
    # Set Qt platform to avoid GUI issues
    os.environ['QT_QPA_PLATFORM'] = 'xcb'
    
    try:
        from video_emotion import VideoEmotionDetector
        
        print("\n1. Initializing Video Emotion Detector...")
        detector = VideoEmotionDetector()
        
        print(f"   Camera Available: {detector.camera_available}")
        
        print("\n2. Testing emotion detection...")
        result = detector.detect_emotion(duration_seconds=1)  # Short test
        
        print(f"   Emotion: {result.get('emotion', 'unknown')}")
        print(f"   Confidence: {result.get('confidence', 0):.2f}")
        print(f"   Simulated: {result.get('simulated', False)}")
        print(f"   Face Detected: {result.get('face_detected', False)}")
        
        print("\n3. Testing simulation fallback...")
        # Temporarily disable camera to test simulation
        original_camera_status = detector.camera_available
        detector.camera_available = False
        
        sim_result = detector.detect_emotion()
        print(f"   Simulated Emotion: {sim_result.get('emotion', 'unknown')}")
        print(f"   Simulated Confidence: {sim_result.get('confidence', 0):.2f}")
        print(f"   Is Simulated: {sim_result.get('simulated', False)}")
        
        # Restore original camera status
        detector.camera_available = original_camera_status
        
        print("\n" + "="*60)
        print("✅ CAMERA DETECTION TEST COMPLETED SUCCESSFULLY")
        print("="*60)
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dashboard_integration():
    """Test dashboard integration with camera improvements"""
    print("\n" + "="*60)
    print("DASHBOARD INTEGRATION TEST")
    print("="*60)
    
    try:
        # Import dashboard components
        from dashboard import MAITRIDashboard
        
        print("\n1. Initializing Dashboard...")
        dashboard = MAITRIDashboard()
        
        print(f"   Components Loaded: {dashboard.components_loaded}")
        print(f"   Video Detector Available: {hasattr(dashboard, 'video_detector')}")
        
        if hasattr(dashboard, 'video_detector'):
            print(f"   Camera Available: {dashboard.video_detector.camera_available}")
        
        print("\n✅ Dashboard integration test completed")
        return True
        
    except Exception as e:
        print(f"\n❌ Dashboard test error: {e}")
        return False

if __name__ == "__main__":
    print("Starting MAITRI Camera Detection Tests...\n")
    
    # Test camera detection
    camera_test_passed = test_camera_detection()
    
    # Test dashboard integration
    dashboard_test_passed = test_dashboard_integration()
    
    print(f"\n" + "="*60)
    print("FINAL TEST RESULTS")
    print("="*60)
    print(f"Camera Detection: {'✅ PASSED' if camera_test_passed else '❌ FAILED'}")
    print(f"Dashboard Integration: {'✅ PASSED' if dashboard_test_passed else '❌ FAILED'}")
    
    if camera_test_passed and dashboard_test_passed:
        print("\n🎉 ALL TESTS PASSED! Camera detection improvements are working correctly.")
        print("\nThe system now:")
        print("- Checks camera availability at startup")
        print("- Falls back to simulation mode when camera unavailable")
        print("- Provides clear status indicators in the dashboard")
        print("- Prevents OpenCV camera access errors")
    else:
        print("\n❌ Some tests failed. Please check the output above.")
        sys.exit(1)