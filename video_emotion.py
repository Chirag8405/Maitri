"""
Video Emotion Detection Module for MAITRI
Uses DeepFace and OpenCV for real-time facial emotion recognition
"""

import cv2
import numpy as np
import logging
from typing import Dict, Any, Optional
import time


class VideoEmotionDetector:
    """Facial emotion detection using webcam or video files"""
    
    def __init__(self):
        """Initialize the video emotion detector"""
        self.logger = logging.getLogger(__name__)
        self.emotion_labels = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
        self.camera_available = False
        
        try:
            # Try to import DeepFace - fallback to simple emotion detection if not available
            try:
                from deepface import DeepFace
                self.use_deepface = True
                self.logger.info("DeepFace loaded successfully for advanced emotion detection")
            except ImportError:
                self.use_deepface = False
                self.logger.warning("DeepFace not available, using fallback emotion detection")
                # Load simple face detector
                self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Check camera availability
            self.camera_available = self._check_camera_availability()
            
        except Exception as e:
            self.logger.error(f"Error initializing video emotion detector: {e}")
            raise
    
    def detect_emotion(self, video_path: Optional[str] = None, duration_seconds: int = 3) -> Dict[str, Any]:
        """
        Detect emotion from video file or live camera feed
        
        Args:
            video_path: Path to video file (None for live camera)
            duration_seconds: How long to analyze for live feed
            
        Returns:
            Dictionary with emotion and confidence
        """
        try:
            # Handle video file analysis
            if video_path:
                cap = cv2.VideoCapture(video_path)
                if not cap.isOpened():
                    raise ValueError(f"Could not open video file: {video_path}")
                self.logger.info(f"Analyzing video file: {video_path}")
            else:
                # For live camera, check availability first
                if not self.camera_available:
                    self.logger.info("Camera not available - using simulation mode")
                    return self._simulate_video_emotion()
                
                # Try to open camera
                cap = cv2.VideoCapture(0)  # Default camera
                if not cap.isOpened():
                    self.logger.warning("Could not access camera - falling back to simulation")
                    return self._simulate_video_emotion()
                self.logger.info("Starting live camera emotion detection")
            
            emotions_detected = []
            start_time = time.time()
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                frame_count += 1
                
                # Analyze every 10th frame for performance
                if frame_count % 10 == 0:
                    emotion_result = self._analyze_frame(frame)
                    if emotion_result:
                        emotions_detected.append(emotion_result)
                
                # For live camera, show preview and stop after duration
                if not video_path:
                    cv2.imshow('MAITRI - Emotion Detection', frame)
                    
                    # Stop after specified duration or if user presses 'q'
                    if cv2.waitKey(1) & 0xFF == ord('q') or (time.time() - start_time) > duration_seconds:
                        break
                
                # For video files, process entire file but limit analysis time
                elif time.time() - start_time > 30:  # Max 30 seconds analysis
                    break
            
            cap.release()
            cv2.destroyAllWindows()
            
            # Process collected emotions
            if emotions_detected:
                result = self._aggregate_emotions(emotions_detected)
                self.logger.info(f"Emotion detection completed: {result['emotion']} ({result['confidence']:.2f})")
                return result
            else:
                self.logger.warning("No faces detected in video")
                return {
                    'emotion': 'neutral',
                    'confidence': 0.1,
                    'face_detected': False,
                    'timestamp': time.time()
                }
                
        except Exception as e:
            self.logger.error(f"Error in emotion detection: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _analyze_frame(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """Analyze a single frame for emotion"""
        try:
            if self.use_deepface:
                return self._analyze_frame_deepface(frame)
            else:
                return self._analyze_frame_simple(frame)
        except Exception as e:
            self.logger.debug(f"Error analyzing frame: {e}")
            return None
    
    def _analyze_frame_deepface(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """Analyze frame using DeepFace"""
        try:
            from deepface import DeepFace
            
            # DeepFace expects RGB format
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Analyze emotion
            result = DeepFace.analyze(rgb_frame, actions=['emotion'], enforce_detection=False)
            
            # Handle both single face and multiple faces results
            if isinstance(result, list) and len(result) > 0:
                emotions = result[0]['emotion']
            elif isinstance(result, dict):
                emotions = result['emotion']
            else:
                return None
            
            # Get dominant emotion
            dominant_emotion = max(emotions.items(), key=lambda x: x[1])
            
            return {
                'emotion': dominant_emotion[0].lower(),
                'confidence': dominant_emotion[1] / 100.0,
                'all_emotions': emotions,
                'face_detected': True,
                'timestamp': time.time()
            }
            
        except Exception as e:
            self.logger.debug(f"DeepFace analysis failed: {e}")
            return None
    
    def _analyze_frame_simple(self, frame: np.ndarray) -> Optional[Dict[str, Any]]:
        """Simple emotion detection using basic computer vision"""
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
            
            if len(faces) > 0:
                # Simple heuristic-based emotion detection
                # This is a very basic implementation - DeepFace is much more accurate
                
                # Get the largest face
                face = max(faces, key=lambda x: x[2] * x[3])
                x, y, w, h = face
                
                # Extract face region
                face_roi = gray[y:y+h, x:x+w]
                
                # Simple features for basic emotion estimation
                brightness = np.mean(face_roi)
                contrast = np.std(face_roi)
                
                # Very basic emotion mapping based on image properties
                # This is just a placeholder - real emotion detection requires ML models
                if brightness > 120 and contrast > 50:
                    emotion = 'happy'
                    confidence = 0.6
                elif brightness < 80:
                    emotion = 'sad'
                    confidence = 0.5
                elif contrast > 60:
                    emotion = 'surprised'
                    confidence = 0.4
                else:
                    emotion = 'neutral'
                    confidence = 0.7
                
                return {
                    'emotion': emotion,
                    'confidence': confidence,
                    'face_detected': True,
                    'face_count': len(faces),
                    'timestamp': time.time()
                }
            
            return None
            
        except Exception as e:
            self.logger.debug(f"Simple emotion analysis failed: {e}")
            return None
    
    def _aggregate_emotions(self, emotions: list) -> Dict[str, Any]:
        """Aggregate multiple emotion detections into a single result"""
        if not emotions:
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'timestamp': time.time()
            }
        
        # Count emotion occurrences weighted by confidence
        emotion_scores = {}
        total_weight = 0
        
        for emotion_data in emotions:
            emotion = emotion_data['emotion']
            confidence = emotion_data['confidence']
            
            if emotion not in emotion_scores:
                emotion_scores[emotion] = 0
            
            emotion_scores[emotion] += confidence
            total_weight += confidence
        
        # Get most confident emotion
        if total_weight > 0:
            # Normalize scores
            for emotion in emotion_scores:
                emotion_scores[emotion] /= total_weight
            
            dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            
            return {
                'emotion': dominant_emotion[0],
                'confidence': dominant_emotion[1],
                'emotion_distribution': emotion_scores,
                'samples_analyzed': len(emotions),
                'face_detected': True,
                'timestamp': time.time()
            }
        else:
            return {
                'emotion': 'neutral',
                'confidence': 0.1,
                'face_detected': False,
                'timestamp': time.time()
            }
    
    def _check_camera_availability(self) -> bool:
        """Check if camera is available with minimal warnings"""
        try:
            import os
            import subprocess
            
            # First try to check if any video devices exist at system level
            video_devices = []
            try:
                # Check for /dev/video* devices
                import glob
                video_devices = glob.glob('/dev/video*')
            except:
                pass
            
            if not video_devices:
                self.logger.info("No video devices found at system level - using simulation mode")
                return False
            
            # Suppress OpenCV warnings more aggressively
            original_log_level = os.environ.get('OPENCV_LOG_LEVEL', '')
            os.environ['OPENCV_LOG_LEVEL'] = 'FATAL'
            
            # Try only the most common camera index first (0)
            try:
                cap = cv2.VideoCapture(0)
                if cap.isOpened():
                    ret, frame = cap.read()
                    cap.release()
                    
                    if ret and frame is not None:
                        # Restore log level
                        if original_log_level:
                            os.environ['OPENCV_LOG_LEVEL'] = original_log_level
                        else:
                            os.environ.pop('OPENCV_LOG_LEVEL', None)
                        
                        self.logger.info("Camera available at index 0")
                        return True
                
                cap.release()
            except Exception:
                pass
            
            # Restore log level
            if original_log_level:
                os.environ['OPENCV_LOG_LEVEL'] = original_log_level
            else:
                os.environ.pop('OPENCV_LOG_LEVEL', None)
                
            self.logger.info("No functional camera detected - simulation mode will be used")
            return False
            
        except Exception as e:
            self.logger.info(f"Camera check failed: {e} - using simulation mode")
            return False
    
    def _simulate_video_emotion(self) -> Dict[str, Any]:
        """Simulate video emotion detection when camera is not available"""
        import random
        
        # Simulate realistic emotion detection with some randomness
        emotions = ['happy', 'neutral', 'calm', 'focused']
        weights = [0.3, 0.4, 0.2, 0.1]  # Bias towards positive emotions for astronaut wellness
        
        emotion = random.choices(emotions, weights=weights)[0]
        confidence = round(random.uniform(0.7, 0.9), 2)
        
        self.logger.info(f"Simulated video emotion: {emotion} (confidence: {confidence})")
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'face_detected': True,  # Simulated as detected
            'simulated': True,
            'timestamp': time.time()
        }
    
    def capture_frame_with_emotion(self) -> Dict[str, Any]:
        """Capture a single frame and analyze emotion for live display"""
        try:
            if not self.camera_available:
                # Return simulated data for dashboard display
                return self._simulate_frame_with_emotion()
            
            # Capture single frame from camera
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                return self._simulate_frame_with_emotion()
            
            ret, frame = cap.read()
            cap.release()
            
            if not ret or frame is None:
                return self._simulate_frame_with_emotion()
            
            # Analyze emotion in the frame
            emotion_result = self._analyze_frame(frame)
            
            # Convert frame to base64 for Streamlit display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            return {
                'frame': frame_rgb,
                'emotion': emotion_result.get('emotion', 'neutral') if emotion_result else 'neutral',
                'confidence': emotion_result.get('confidence', 0.0) if emotion_result else 0.0,
                'face_detected': emotion_result.get('face_detected', False) if emotion_result else False,
                'timestamp': time.time(),
                'simulated': False
            }
            
        except Exception as e:
            self.logger.warning(f"Frame capture failed: {e}")
            return self._simulate_frame_with_emotion()
    
    def _simulate_frame_with_emotion(self) -> Dict[str, Any]:
        """Generate simulated frame with emotion data for dashboard"""
        import random
        
        # Create a simple placeholder frame
        frame = np.ones((480, 640, 3), dtype=np.uint8) * 128  # Gray background
        
        # Add text overlay for simulation
        cv2.putText(frame, "SIMULATION MODE", (150, 200), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
        cv2.putText(frame, "Camera Not Available", (180, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (200, 200, 200), 2)
        
        # Generate random but realistic emotion
        emotions = ['happy', 'neutral', 'calm', 'focused']
        weights = [0.3, 0.4, 0.2, 0.1]
        emotion = random.choices(emotions, weights=weights)[0]
        confidence = round(random.uniform(0.7, 0.9), 2)
        
        return {
            'frame': frame,
            'emotion': emotion,
            'confidence': confidence,
            'face_detected': True,  # Simulated as detected
            'timestamp': time.time(),
            'simulated': True
        }
    
    def test_camera(self) -> bool:
        """Test if camera is accessible"""
        try:
            cap = cv2.VideoCapture(0)
            if cap.isOpened():
                ret, frame = cap.read()
                cap.release()
                return ret and frame is not None
            return False
        except:
            return False