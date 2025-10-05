"""
Emotion Fusion Engine for MAITRI
Combines facial and voice emotion outputs using weighted averaging and rules
"""

import logging
import numpy as np
from typing import Dict, Any, Optional, List
import time


class EmotionFusionEngine:
    """Fuses multiple emotion detection modalities into a unified result"""
    
    def __init__(self, video_weight: float = 0.6, voice_weight: float = 0.4):
        """
        Initialize the emotion fusion engine
        
        Args:
            video_weight: Weight for video emotion (0-1)
            voice_weight: Weight for voice emotion (0-1)
        """
        self.logger = logging.getLogger(__name__)
        
        # Normalize weights
        total_weight = video_weight + voice_weight
        self.video_weight = video_weight / total_weight
        self.voice_weight = voice_weight / total_weight
        
        # Emotion mapping and compatibility matrix
        self.emotion_mapping = {
            # Video emotions -> standardized emotions
            'angry': 'angry',
            'disgust': 'frustrated',
            'fear': 'anxious', 
            'happy': 'happy',
            'sad': 'sad',
            'surprise': 'alert',
            'neutral': 'neutral',
            
            # Voice emotions -> standardized emotions
            'calm': 'calm',
            'stressed': 'stressed',
            'anxious': 'anxious',
            'frustrated': 'frustrated',
            'alert': 'alert'
        }
        
        # Compatibility matrix for emotion fusion
        # Higher values indicate emotions that reinforce each other
        self.compatibility_matrix = {
            ('happy', 'happy'): 1.0,
            ('happy', 'calm'): 0.8,
            ('happy', 'alert'): 0.6,
            
            ('sad', 'sad'): 1.0,
            ('sad', 'calm'): 0.3,
            ('sad', 'frustrated'): 0.7,
            
            ('angry', 'stressed'): 1.0,
            ('angry', 'frustrated'): 0.9,
            ('angry', 'anxious'): 0.7,
            
            ('neutral', 'calm'): 0.9,
            ('neutral', 'neutral'): 1.0,
            
            ('anxious', 'stressed'): 0.8,
            ('anxious', 'anxious'): 1.0,
            
            ('alert', 'happy'): 0.6,
            ('alert', 'alert'): 1.0,
            ('alert', 'stressed'): 0.4,
            
            ('frustrated', 'angry'): 0.8,
            ('frustrated', 'stressed'): 0.7,
            ('frustrated', 'frustrated'): 1.0
        }
        
        self.logger.info(f"Emotion fusion engine initialized with weights - Video: {self.video_weight:.2f}, Voice: {self.voice_weight:.2f}")
    
    def fuse_emotions(self, video_emotion: Dict[str, Any], voice_emotion: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fuse video and voice emotions into a unified result
        
        Args:
            video_emotion: Video emotion detection result
            voice_emotion: Voice emotion detection result
            
        Returns:
            Fused emotion result with confidence score
        """
        try:
            self.logger.debug(f"Fusing emotions - Video: {video_emotion.get('emotion', 'unknown')}, Voice: {voice_emotion.get('emotion', 'unknown')}")
            
            # Standardize emotions
            video_std = self._standardize_emotion(video_emotion)
            voice_std = self._standardize_emotion(voice_emotion)
            
            # Check if both emotions are valid
            if not video_std or not voice_std:
                return self._handle_single_modality(video_std, voice_std)
            
            # Calculate fusion using multiple methods
            weighted_result = self._weighted_fusion(video_std, voice_std)
            compatibility_result = self._compatibility_fusion(video_std, voice_std)
            
            # Combine both approaches
            final_result = self._combine_fusion_results(weighted_result, compatibility_result, video_std, voice_std)
            
            self.logger.info(f"Emotion fusion completed: {final_result['emotion']} (confidence: {final_result['confidence']:.2f})")
            return final_result
            
        except Exception as e:
            self.logger.error(f"Error in emotion fusion: {e}")
            return {
                'emotion': 'neutral',
                'confidence': 0.1,
                'error': str(e),
                'fusion_method': 'error_fallback',
                'timestamp': time.time()
            }
    
    def _standardize_emotion(self, emotion_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Standardize emotion data from different modalities"""
        if not emotion_data or 'emotion' not in emotion_data:
            return None
        
        raw_emotion = emotion_data['emotion'].lower()
        std_emotion = self.emotion_mapping.get(raw_emotion, raw_emotion)
        confidence = emotion_data.get('confidence', 0.0)
        
        # Filter out very low confidence results
        if confidence < 0.1:
            return None
        
        return {
            'emotion': std_emotion,
            'confidence': confidence,
            'original_emotion': raw_emotion,
            'modality': emotion_data.get('modality', 'unknown'),
            'timestamp': emotion_data.get('timestamp', time.time())
        }
    
    def _weighted_fusion(self, video_emotion: Dict[str, Any], voice_emotion: Dict[str, Any]) -> Dict[str, Any]:
        """Perform weighted average fusion of emotions"""
        
        # If emotions are the same, combine confidences
        if video_emotion['emotion'] == voice_emotion['emotion']:
            combined_confidence = (
                video_emotion['confidence'] * self.video_weight + 
                voice_emotion['confidence'] * self.voice_weight
            )
            # Boost confidence when both modalities agree
            combined_confidence = min(0.95, combined_confidence * 1.2)
            
            return {
                'emotion': video_emotion['emotion'],
                'confidence': combined_confidence,
                'fusion_method': 'weighted_agreement'
            }
        
        # If emotions differ, choose based on weighted confidence
        video_score = video_emotion['confidence'] * self.video_weight
        voice_score = voice_emotion['confidence'] * self.voice_weight
        
        if video_score > voice_score:
            selected_emotion = video_emotion['emotion']
            confidence = video_score
            dominant_modality = 'video'
        else:
            selected_emotion = voice_emotion['emotion']
            confidence = voice_score
            dominant_modality = 'voice'
        
        # Reduce confidence when modalities disagree
        disagreement_penalty = 0.8
        confidence *= disagreement_penalty
        
        return {
            'emotion': selected_emotion,
            'confidence': confidence,
            'fusion_method': 'weighted_selection',
            'dominant_modality': dominant_modality
        }
    
    def _compatibility_fusion(self, video_emotion: Dict[str, Any], voice_emotion: Dict[str, Any]) -> Dict[str, Any]:
        """Fuse emotions based on compatibility matrix"""
        
        video_em = video_emotion['emotion']
        voice_em = voice_emotion['emotion']
        
        # Check compatibility in both directions
        compatibility = max(
            self.compatibility_matrix.get((video_em, voice_em), 0.2),
            self.compatibility_matrix.get((voice_em, video_em), 0.2)
        )
        
        # If highly compatible, create blended emotion
        if compatibility > 0.7:
            # For compatible emotions, choose the more confident one
            if video_emotion['confidence'] > voice_emotion['confidence']:
                primary_emotion = video_emotion
                secondary_confidence = voice_emotion['confidence']
            else:
                primary_emotion = voice_emotion
                secondary_confidence = video_emotion['confidence']
            
            # Boost confidence based on compatibility
            boosted_confidence = min(0.95, 
                primary_emotion['confidence'] + (secondary_confidence * compatibility * 0.3))
            
            return {
                'emotion': primary_emotion['emotion'],
                'confidence': boosted_confidence,
                'fusion_method': 'compatibility_boost',
                'compatibility_score': compatibility
            }
        
        # For incompatible emotions, apply conflict resolution
        else:
            return self._resolve_emotion_conflict(video_emotion, voice_emotion, compatibility)
    
    def _resolve_emotion_conflict(self, video_emotion: Dict[str, Any], voice_emotion: Dict[str, Any], 
                                 compatibility: float) -> Dict[str, Any]:
        """Resolve conflicts between incompatible emotions"""
        
        # Priority rules for astronaut well-being
        stress_emotions = ['angry', 'anxious', 'stressed', 'frustrated']
        positive_emotions = ['happy', 'calm', 'alert']
        
        video_em = video_emotion['emotion']
        voice_em = voice_emotion['emotion']
        
        # Priority 1: Stress emotions take precedence (safety critical)
        if video_em in stress_emotions or voice_em in stress_emotions:
            if video_em in stress_emotions and voice_em in stress_emotions:
                # Both are stress - choose more confident
                if video_emotion['confidence'] > voice_emotion['confidence']:
                    selected = video_emotion
                else:
                    selected = voice_emotion
            elif video_em in stress_emotions:
                selected = video_emotion
            else:
                selected = voice_emotion
            
            # Reduce confidence due to conflict but keep stress detection
            confidence = selected['confidence'] * 0.7
            
            return {
                'emotion': selected['emotion'],
                'confidence': confidence,
                'fusion_method': 'stress_priority',
                'conflict_detected': True
            }
        
        # Priority 2: If one is neutral, lean towards the other
        if video_em == 'neutral':
            return {
                'emotion': voice_emotion['emotion'],
                'confidence': voice_emotion['confidence'] * 0.8,
                'fusion_method': 'neutral_resolution'
            }
        elif voice_em == 'neutral':
            return {
                'emotion': video_emotion['emotion'],
                'confidence': video_emotion['confidence'] * 0.8,
                'fusion_method': 'neutral_resolution'
            }
        
        # Priority 3: Choose based on confidence with penalty
        if video_emotion['confidence'] > voice_emotion['confidence']:
            selected = video_emotion
        else:
            selected = voice_emotion
        
        # Apply conflict penalty
        conflict_penalty = 0.6
        confidence = selected['confidence'] * conflict_penalty
        
        return {
            'emotion': selected['emotion'],
            'confidence': confidence,
            'fusion_method': 'conflict_resolution',
            'compatibility_score': compatibility
        }
    
    def _combine_fusion_results(self, weighted_result: Dict[str, Any], compatibility_result: Dict[str, Any],
                              video_emotion: Dict[str, Any], voice_emotion: Dict[str, Any]) -> Dict[str, Any]:
        """Combine weighted and compatibility fusion results"""
        
        # If both methods agree on emotion, combine confidences
        if weighted_result['emotion'] == compatibility_result['emotion']:
            final_confidence = (weighted_result['confidence'] + compatibility_result['confidence']) / 2
            # Boost confidence when multiple methods agree
            final_confidence = min(0.95, final_confidence * 1.1)
            
            fusion_method = f"{weighted_result['fusion_method']}_+_{compatibility_result['fusion_method']}"
        else:
            # Methods disagree - choose the more confident result
            if weighted_result['confidence'] > compatibility_result['confidence']:
                final_result = weighted_result
            else:
                final_result = compatibility_result
            
            final_confidence = final_result['confidence'] * 0.9  # Small penalty for method disagreement
            fusion_method = f"{final_result['fusion_method']}_selected"
        
        return {
            'emotion': weighted_result['emotion'] if weighted_result['confidence'] > compatibility_result['confidence'] 
                      else compatibility_result['emotion'],
            'confidence': final_confidence,
            'fusion_method': fusion_method,
            'video_emotion': video_emotion['emotion'],
            'voice_emotion': voice_emotion['emotion'],
            'video_confidence': video_emotion['confidence'],
            'voice_confidence': voice_emotion['confidence'],
            'modality_weights': {
                'video': self.video_weight,
                'voice': self.voice_weight
            },
            'timestamp': time.time()
        }
    
    def _handle_single_modality(self, video_emotion: Optional[Dict[str, Any]], 
                               voice_emotion: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Handle cases where only one modality is available"""
        
        if video_emotion and not voice_emotion:
            self.logger.info("Using video emotion only (voice not available)")
            return {
                **video_emotion,
                'fusion_method': 'video_only',
                'confidence': video_emotion['confidence'] * 0.8,  # Slight penalty for single modality
                'timestamp': time.time()
            }
        elif voice_emotion and not video_emotion:
            self.logger.info("Using voice emotion only (video not available)")
            return {
                **voice_emotion,
                'fusion_method': 'voice_only',
                'confidence': voice_emotion['confidence'] * 0.8,  # Slight penalty for single modality
                'timestamp': time.time()
            }
        else:
            self.logger.warning("No valid emotions from either modality")
            return {
                'emotion': 'neutral',
                'confidence': 0.1,
                'fusion_method': 'fallback',
                'timestamp': time.time()
            }
    
    def update_weights(self, video_weight: float, voice_weight: float):
        """Update fusion weights dynamically"""
        total_weight = video_weight + voice_weight
        self.video_weight = video_weight / total_weight
        self.voice_weight = voice_weight / total_weight
        
        self.logger.info(f"Updated fusion weights - Video: {self.video_weight:.2f}, Voice: {self.voice_weight:.2f}")
    
    def get_emotion_trends(self, emotion_history: List[Dict[str, Any]], window_size: int = 5) -> Dict[str, Any]:
        """Analyze emotion trends over time"""
        if len(emotion_history) < window_size:
            return {'trend': 'insufficient_data', 'stability': 0.0}
        
        recent_emotions = emotion_history[-window_size:]
        emotions = [entry['emotion'] for entry in recent_emotions]
        confidences = [entry['confidence'] for entry in recent_emotions]
        
        # Calculate stability (consistency of emotions)
        unique_emotions = set(emotions)
        stability = 1.0 - (len(unique_emotions) - 1) / len(emotions)
        
        # Identify trend
        stress_emotions = ['angry', 'anxious', 'stressed', 'frustrated', 'sad']
        stress_count = sum(1 for em in emotions if em in stress_emotions)
        
        if stress_count >= window_size * 0.7:
            trend = 'deteriorating'
        elif stress_count <= window_size * 0.3:
            trend = 'stable_positive'
        else:
            trend = 'mixed'
        
        return {
            'trend': trend,
            'stability': stability,
            'stress_ratio': stress_count / len(emotions),
            'avg_confidence': np.mean(confidences),
            'dominant_emotion': max(set(emotions), key=emotions.count)
        }