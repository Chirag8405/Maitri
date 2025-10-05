"""
Voice Emotion Detection Module for MAITRI
Uses librosa and audio analysis for emotion recognition from speech
"""

import numpy as np
import librosa
import logging
from typing import Dict, Any, Optional, List
import time
import os


class VoiceEmotionDetector:
    """Voice emotion detection from audio recordings or microphone input"""
    
    def __init__(self):
        """Initialize the voice emotion detector"""
        self.logger = logging.getLogger(__name__)
        self.sample_rate = 22050
        self.emotion_labels = ['calm', 'happy', 'sad', 'angry', 'fearful', 'disgusted', 'surprised', 'neutral']
        
        # Emotion mapping for astronaut contexts
        self.emotion_mapping = {
            'calm': 'calm',
            'happy': 'happy', 
            'sad': 'sad',
            'angry': 'stressed',
            'fearful': 'anxious',
            'disgusted': 'frustrated',
            'surprised': 'alert',
            'neutral': 'neutral'
        }
        
        try:
            # Test librosa installation
            import librosa
            self.logger.info("Librosa loaded successfully for audio emotion detection")
        except ImportError:
            self.logger.error("Librosa not installed - audio emotion detection unavailable")
            raise ImportError("Please install librosa: pip install librosa")
    
    def analyze_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Analyze emotion from audio file
        
        Args:
            audio_path: Path to audio file
            
        Returns:
            Dictionary with emotion and confidence
        """
        try:
            if not os.path.exists(audio_path):
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            
            self.logger.info(f"Analyzing audio file: {audio_path}")
            
            # Load audio file
            audio_data, sr = librosa.load(audio_path, sr=self.sample_rate, duration=30)
            
            # Extract audio features
            features = self._extract_audio_features(audio_data, sr)
            
            # Classify emotion based on features
            emotion_result = self._classify_emotion(features)
            
            self.logger.info(f"Voice emotion analysis completed: {emotion_result['emotion']} ({emotion_result['confidence']:.2f})")
            return emotion_result
            
        except Exception as e:
            self.logger.error(f"Error in voice emotion analysis: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def record_and_analyze(self, duration_seconds: int = 5) -> Dict[str, Any]:
        """
        Record audio from microphone and analyze emotion
        
        Args:
            duration_seconds: Recording duration
            
        Returns:
            Dictionary with emotion and confidence
        """
        try:
            import sounddevice as sd
            
            self.logger.info(f"Recording audio for {duration_seconds} seconds...")
            
            # Record audio
            audio_data = sd.rec(int(duration_seconds * self.sample_rate), 
                              samplerate=self.sample_rate, 
                              channels=1, 
                              dtype='float32')
            sd.wait()  # Wait for recording to complete
            
            # Flatten audio data
            audio_data = audio_data.flatten()
            
            # Extract features
            features = self._extract_audio_features(audio_data, self.sample_rate)
            
            # Classify emotion
            emotion_result = self._classify_emotion(features)
            
            self.logger.info(f"Live voice emotion detected: {emotion_result['emotion']} ({emotion_result['confidence']:.2f})")
            return emotion_result
            
        except ImportError:
            self.logger.warning("sounddevice not available for live recording")
            return self._simulate_voice_emotion()
        except Exception as e:
            self.logger.error(f"Error in live voice analysis: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _extract_audio_features(self, audio_data: np.ndarray, sr: int) -> Dict[str, float]:
        """Extract audio features for emotion classification"""
        try:
            features = {}
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio_data, sr=sr)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            features['spectral_centroid_std'] = np.std(spectral_centroids)
            
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio_data, sr=sr)[0]
            features['spectral_rolloff_mean'] = np.mean(spectral_rolloff)
            features['spectral_rolloff_std'] = np.std(spectral_rolloff)
            
            zero_crossing_rate = librosa.feature.zero_crossing_rate(audio_data)[0]
            features['zcr_mean'] = np.mean(zero_crossing_rate)
            features['zcr_std'] = np.std(zero_crossing_rate)
            
            # MFCCs (Mel-frequency cepstral coefficients)
            mfccs = librosa.feature.mfcc(y=audio_data, sr=sr, n_mfcc=13)
            for i in range(13):
                features[f'mfcc_{i}_mean'] = np.mean(mfccs[i])
                features[f'mfcc_{i}_std'] = np.std(mfccs[i])
            
            # Chroma features
            chroma = librosa.feature.chroma_stft(y=audio_data, sr=sr)
            features['chroma_mean'] = np.mean(chroma)
            features['chroma_std'] = np.std(chroma)
            
            # Tempo
            tempo, _ = librosa.beat.beat_track(y=audio_data, sr=sr)
            features['tempo'] = tempo
            
            # RMS Energy
            rms = librosa.feature.rms(y=audio_data)[0]
            features['rms_mean'] = np.mean(rms)
            features['rms_std'] = np.std(rms)
            
            # Spectral bandwidth
            spectral_bandwidth = librosa.feature.spectral_bandwidth(y=audio_data, sr=sr)[0]
            features['spectral_bandwidth_mean'] = np.mean(spectral_bandwidth)
            features['spectral_bandwidth_std'] = np.std(spectral_bandwidth)
            
            return features
            
        except Exception as e:
            self.logger.error(f"Error extracting audio features: {e}")
            return {}
    
    def _classify_emotion(self, features: Dict[str, float]) -> Dict[str, Any]:
        """
        Classify emotion based on extracted features using rule-based approach
        In a production system, this would use a trained ML model
        """
        try:
            if not features:
                return {
                    'emotion': 'neutral',
                    'confidence': 0.1,
                    'timestamp': time.time()
                }
            
            # Rule-based emotion classification using audio features
            # These rules are simplified heuristics - a real system would use trained models
            
            emotion_scores = {
                'happy': 0.0,
                'sad': 0.0,
                'angry': 0.0,
                'calm': 0.0,
                'stressed': 0.0,
                'neutral': 0.2  # Default baseline
            }
            
            # Energy-based rules
            rms_mean = features.get('rms_mean', 0)
            if rms_mean > 0.02:
                emotion_scores['happy'] += 0.3
                emotion_scores['angry'] += 0.2
            elif rms_mean < 0.005:
                emotion_scores['sad'] += 0.3
                emotion_scores['calm'] += 0.2
            
            # Spectral centroid (brightness of sound)
            spectral_centroid = features.get('spectral_centroid_mean', 0)
            if spectral_centroid > 3000:
                emotion_scores['happy'] += 0.2
                emotion_scores['stressed'] += 0.15
            elif spectral_centroid < 1500:
                emotion_scores['sad'] += 0.2
                emotion_scores['calm'] += 0.1
            
            # Zero crossing rate (voice roughness/smoothness)
            zcr_mean = features.get('zcr_mean', 0)
            if zcr_mean > 0.1:
                emotion_scores['angry'] += 0.25
                emotion_scores['stressed'] += 0.2
            elif zcr_mean < 0.05:
                emotion_scores['calm'] += 0.25
                emotion_scores['sad'] += 0.1
            
            # Tempo-based indicators
            tempo = features.get('tempo', 120)
            if tempo > 140:
                emotion_scores['happy'] += 0.2
                emotion_scores['stressed'] += 0.15
            elif tempo < 80:
                emotion_scores['sad'] += 0.2
                emotion_scores['calm'] += 0.15
            
            # MFCC-based rules (voice quality)
            mfcc_1_mean = features.get('mfcc_1_mean', 0)
            if abs(mfcc_1_mean) > 50:
                emotion_scores['angry'] += 0.15
            elif abs(mfcc_1_mean) < 20:
                emotion_scores['calm'] += 0.15
            
            # Spectral bandwidth (voice tension)
            bandwidth_std = features.get('spectral_bandwidth_std', 0)
            if bandwidth_std > 1000:
                emotion_scores['stressed'] += 0.2
                emotion_scores['angry'] += 0.15
            
            # Find dominant emotion
            dominant_emotion = max(emotion_scores.items(), key=lambda x: x[1])
            
            # Map to astronaut-relevant emotions
            mapped_emotion = self.emotion_mapping.get(dominant_emotion[0], dominant_emotion[0])
            
            # Calculate confidence based on score separation
            sorted_emotions = sorted(emotion_scores.items(), key=lambda x: x[1], reverse=True)
            confidence = min(0.95, max(0.1, sorted_emotions[0][1]))
            
            # If scores are too close, reduce confidence
            if len(sorted_emotions) > 1 and sorted_emotions[0][1] - sorted_emotions[1][1] < 0.1:
                confidence *= 0.7
            
            return {
                'emotion': mapped_emotion,
                'confidence': confidence,
                'emotion_scores': emotion_scores,
                'features_used': list(features.keys()),
                'timestamp': time.time()
            }
            
        except Exception as e:
            self.logger.error(f"Error in emotion classification: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.0,
                'error': str(e),
                'timestamp': time.time()
            }
    
    def _simulate_voice_emotion(self) -> Dict[str, Any]:
        """Simulate voice emotion detection for demo purposes when microphone isn't available"""
        # This is for demonstration - randomly select an emotion with some logic
        import random
        
        emotions = ['calm', 'happy', 'neutral', 'sad', 'stressed']
        weights = [0.3, 0.2, 0.3, 0.1, 0.1]  # Bias towards calmer emotions
        
        emotion = random.choices(emotions, weights=weights)[0]
        confidence = random.uniform(0.6, 0.9)
        
        self.logger.info(f"Simulated voice emotion: {emotion} (confidence: {confidence:.2f})")
        
        return {
            'emotion': emotion,
            'confidence': confidence,
            'simulated': True,
            'timestamp': time.time()
        }
    
    def test_microphone(self) -> bool:
        """Test if microphone is accessible"""
        try:
            import sounddevice as sd
            # Try to record 1 second of silence
            audio_data = sd.rec(int(1 * self.sample_rate), 
                              samplerate=self.sample_rate, 
                              channels=1, 
                              dtype='float32')
            sd.wait()
            return audio_data is not None and len(audio_data) > 0
        except:
            return False
    
    def get_supported_audio_formats(self) -> List[str]:
        """Get list of supported audio formats"""
        return ['.wav', '.mp3', '.flac', '.ogg', '.m4a']