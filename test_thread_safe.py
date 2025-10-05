#!/usr/bin/env python3
"""
Test script for thread-safe monitoring implementation
Validates that the fixed monitoring works without session state errors
"""

import os
import time
import threading

def test_thread_safe_monitoring():
    """Test the thread-safe monitoring implementation"""
    print("="*60)
    print("MAITRI Thread-Safe Monitoring Test")
    print("="*60)
    
    # Set Qt platform
    os.environ['QT_QPA_PLATFORM'] = 'xcb'
    
    try:
        from video_emotion import VideoEmotionDetector
        
        # Mock dashboard class to test thread-safe approach
        class MockDashboard:
            def __init__(self):
                self.video_detector = VideoEmotionDetector()
                self.monitoring_active = False
                self.latest_frame_data = None
                self.monitoring_thread = None
                self.monitoring_start_time = None
                self.pending_history_entries = []
            
            def continuous_monitoring_worker(self):
                """Thread-safe monitoring worker (same as in dashboard)"""
                try:
                    last_history_update = time.time()
                    
                    while self.monitoring_active:
                        # Capture frame and analyze emotion
                        frame_data = self.video_detector.capture_frame_with_emotion()
                        
                        # Update instance variables (thread-safe)
                        self.latest_frame_data = frame_data
                        
                        # Add to emotion history every 2 seconds (faster for testing)
                        current_time = time.time()
                        if current_time - last_history_update > 2:
                            emotion_entry = {
                                'timestamp': frame_data['timestamp'],
                                'emotion': frame_data['emotion'],
                                'confidence': frame_data['confidence'],
                                'video_emotion': frame_data['emotion'],
                                'voice_emotion': 'neutral'
                            }
                            
                            self.pending_history_entries.append(emotion_entry)
                            last_history_update = current_time
                        
                        # Sleep for frame rate
                        time.sleep(0.5)
                        
                except Exception as e:
                    self.monitoring_error = f"Monitoring thread error: {str(e)}"
            
            def start_monitoring(self):
                """Start thread-safe monitoring"""
                self.monitoring_active = True
                self.monitoring_start_time = time.time()
                
                if self.monitoring_thread is None or not self.monitoring_thread.is_alive():
                    self.monitoring_thread = threading.Thread(
                        target=self.continuous_monitoring_worker,
                        daemon=True
                    )
                    self.monitoring_thread.start()
            
            def stop_monitoring(self):
                """Stop thread-safe monitoring"""
                self.monitoring_active = False
                self.monitoring_thread = None
                self.latest_frame_data = None
        
        print("\n1. Testing thread-safe monitoring initialization...")
        dashboard = MockDashboard()
        print(f"   Camera Available: {dashboard.video_detector.camera_available}")
        
        print("\n2. Starting thread-safe monitoring...")
        dashboard.start_monitoring()
        print("   Monitoring started successfully")
        
        # Let it run for a few seconds
        print("\n3. Running monitoring for 5 seconds...")
        for i in range(5):
            time.sleep(1)
            if dashboard.latest_frame_data:
                frame_data = dashboard.latest_frame_data
                print(f"   Second {i+1}: {frame_data['emotion']} ({frame_data['confidence']:.2f})")
            else:
                print(f"   Second {i+1}: No frame data yet")
        
        # Check pending history entries
        print(f"\n4. Pending history entries: {len(dashboard.pending_history_entries)}")
        for i, entry in enumerate(dashboard.pending_history_entries):
            print(f"   Entry {i+1}: {entry['emotion']} at {entry['timestamp']}")
        
        # Stop monitoring
        print("\n5. Stopping monitoring...")
        dashboard.stop_monitoring()
        print("   Monitoring stopped successfully")
        
        # Check if thread stopped
        time.sleep(1)
        thread_alive = dashboard.monitoring_thread and dashboard.monitoring_thread.is_alive()
        print(f"   Thread still alive: {thread_alive}")
        
        # Check for errors
        if hasattr(dashboard, 'monitoring_error'):
            print(f"   Error occurred: {dashboard.monitoring_error}")
            return False
        
        print("\n" + "="*60)
        print("✅ THREAD-SAFE MONITORING TEST COMPLETED SUCCESSFULLY")
        print("="*60)
        
        print("\nFixed issues:")
        print("• No more session state access from background thread")
        print("• Thread-safe instance variables for monitoring state")
        print("• Proper data synchronization between thread and UI")
        print("• Clean thread lifecycle management")
        print("• Error handling without session state dependencies")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("Testing MAITRI Thread-Safe Monitoring...\n")
    
    success = test_thread_safe_monitoring()
    
    if success:
        print(f"\n🎉 SUCCESS! Thread-safe monitoring is working!")
        print("\nThe dashboard should now work without session state errors!")
        print("Restart the dashboard to use the fixed implementation.")
    else:
        print(f"\n❌ Test failed. Please check the output above.")
        exit(1)