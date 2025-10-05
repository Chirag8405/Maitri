"""
Dialogue Engine for MAITRI
Provides empathetic responses and activity recommendations based on detected emotions
"""

import logging
import random
from typing import Dict, Any, List, Optional
import time
import json
import os


class DialogueEngine:
    """Generates empathetic responses and wellness recommendations for astronauts"""
    
    def __init__(self):
        """Initialize the dialogue engine with response templates and activities"""
        self.logger = logging.getLogger(__name__)
        
        # Empathetic response templates for different emotions
        self.response_templates = {
            'happy': [
                "I'm glad to see you're in such good spirits! Your positive energy is wonderful to observe.",
                "It's great that you're feeling happy. This positive state can help you perform at your best.",
                "Your happiness is contagious! This is an excellent time to tackle challenging tasks.",
                "I can see you're doing well emotionally. Keep nurturing this positive state."
            ],
            
            'calm': [
                "You seem very centered and peaceful right now. This is an ideal state for focused work.",
                "Your calm demeanor shows great emotional regulation. Well done maintaining your composure.",
                "I observe a sense of tranquility in you. This balanced state is beneficial for decision-making.",
                "You're demonstrating excellent emotional stability. This calm energy is valuable in space."
            ],
            
            'neutral': [
                "You appear to be in a balanced emotional state. How are you feeling about your current tasks?",
                "I'm reading a neutral emotional baseline from you. Is there anything on your mind?",
                "Your emotional state seems steady. This is a good foundation for whatever comes next.",
                "You're maintaining good emotional equilibrium. Let me know if you need any support."
            ],
            
            'sad': [
                "I can sense some sadness in you right now. It's completely normal to have these feelings, especially in isolation.",
                "You seem to be experiencing some low feelings. Remember that you're doing incredibly important work.",
                "I notice you might be feeling down. Your emotions are valid, and I'm here to support you.",
                "It appears you're going through a difficult moment. These feelings are part of the human experience, even in space."
            ],
            
            'angry': [
                "I can detect some frustration or anger. Take some deep breaths - your wellbeing is my priority.",
                "You seem agitated right now. Let's work together to find healthy ways to process these feelings.",
                "I sense some anger or frustration. It's important we address this before it affects your mission performance.",
                "Your stress levels appear elevated. Let's focus on some techniques to help you regain emotional balance."
            ],
            
            'stressed': [
                "I can see you're experiencing significant stress. Remember, you have excellent training and support systems.",
                "Your stress indicators are elevated. This is your body's way of responding to challenges - let's work through this together.",
                "I detect high stress levels. It's crucial we implement some stress-reduction strategies right now.",
                "You're showing signs of stress. This is completely understandable given your demanding environment."
            ],
            
            'anxious': [
                "I sense some anxiety in you. Remember that you're highly trained and capable of handling whatever comes your way.",
                "Your anxiety is understandable given the unique challenges of your environment. Let's work on some grounding techniques.",
                "I can detect feelings of anxiety. These are normal responses, and we have proven methods to help manage them.",
                "You seem anxious right now. Your safety and wellbeing are paramount - let's focus on calming strategies."
            ],
            
            'frustrated': [
                "I can sense your frustration. These feelings are valid responses to challenging situations.",
                "You appear frustrated. Let's channel this energy into productive problem-solving strategies.",
                "Your frustration is coming through clearly. Sometimes these feelings can actually motivate positive change.",
                "I detect frustration in your demeanor. This is a normal response to obstacles - let's work through this."
            ],
            
            'alert': [
                "You seem very alert and focused right now. This heightened awareness can be very beneficial for tasks requiring attention.",
                "I can see you're in a highly alert state. This level of awareness is excellent for critical operations.",
                "Your alertness levels are high. This focused energy is perfect for important mission activities.",
                "You appear very attentive and alert. This mental state is ideal for complex problem-solving."
            ]
        }
        
        # Activity recommendations for each emotional state
        self.activity_recommendations = {
            'happy': [
                "Consider tackling that challenging task you've been putting off - your positive energy will help!",
                "This might be a good time to record a video message for your family back home.",
                "Use this positive energy to mentor a crew member or share your enthusiasm.",
                "Consider doing some creative work or engaging in a hobby you enjoy."
            ],
            
            'calm': [
                "This is an excellent time for meditation or mindfulness exercises.",
                "Consider doing some detailed technical work that requires steady focus.",
                "Try some gentle stretching or yoga to maintain your physical wellbeing.",
                "This calm state is perfect for journaling or reflective activities."
            ],
            
            'neutral': [
                "Consider doing a quick emotional check-in with yourself through journaling.",
                "This might be a good time for routine maintenance tasks or organization.",
                "Try engaging in a social activity with your crewmates if possible.",
                "Consider doing some light exercise to boost your energy levels."
            ],
            
            'sad': [
                "Try listening to your favorite music or looking at photos from home.",
                "Consider reaching out to connect with a crewmate for social support.",
                "Gentle exercise like walking or stretching might help improve your mood.",
                "Writing in a journal about your feelings can be very therapeutic.",
                "Contact mission support if you need someone to talk to - they're always available."
            ],
            
            'angry': [
                "Take 10 slow, deep breaths. Focus on extending your exhale longer than your inhale.",
                "Try some vigorous exercise to help release tension safely.",
                "Practice the '5-4-3-2-1' grounding technique: name 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste.",
                "Step away from the current situation for 10 minutes if possible.",
                "Consider talking to mission support about what's causing your frustration."
            ],
            
            'stressed': [
                "Practice progressive muscle relaxation starting from your toes and working up.",
                "Try the 4-7-8 breathing technique: inhale for 4, hold for 7, exhale for 8.",
                "Take a few minutes to organize your workspace - physical order can help mental clarity.",
                "Consider delegating tasks if possible, or ask for assistance from your team.",
                "Review your schedule and prioritize only the most essential tasks for now."
            ],
            
            'anxious': [
                "Practice box breathing: inhale for 4, hold for 4, exhale for 4, hold for 4.",
                "Try a 5-minute guided meditation - I can help you find calming resources.",
                "Focus on one small, manageable task at a time to build confidence.",
                "Remind yourself of three things that are going well in your mission right now.",
                "Consider contacting Earth for some familiar voices and reassurance."
            ],
            
            'frustrated': [
                "Take a short break from whatever is causing frustration and return with fresh perspective.",
                "Try breaking down the challenging task into smaller, more manageable steps.",
                "Consider asking a crewmate for their perspective on the problem.",
                "Channel this energy into physical exercise to clear your mind.",
                "Remember that obstacles are opportunities for creative problem-solving."
            ],
            
            'alert': [
                "This is an excellent time for complex problem-solving or learning new skills.",
                "Consider tackling high-priority mission objectives that require sharp focus.",
                "Use this mental clarity for detailed planning or analysis work.",
                "This might be a good time for critical system checks or monitoring tasks."
            ]
        }
        
        # Emergency escalation triggers
        self.escalation_triggers = {
            'severe_stress': ['angry', 'stressed', 'anxious'],
            'persistent_negative': ['sad', 'frustrated', 'angry', 'anxious'],
            'isolation_concerns': ['sad', 'neutral']  # If persistent
        }
        
        self.logger.info("Dialogue engine initialized with empathetic response system")
    
    def generate_response(self, emotion_data: Dict[str, Any]) -> str:
        """
        Generate an empathetic response based on detected emotion
        
        Args:
            emotion_data: Emotion detection result with emotion and confidence
            
        Returns:
            Personalized empathetic response string
        """
        try:
            emotion = emotion_data.get('emotion', 'neutral').lower()
            confidence = emotion_data.get('confidence', 0.0)
            
            # Get base response template
            templates = self.response_templates.get(emotion, self.response_templates['neutral'])
            base_response = random.choice(templates)
            
            # Modify response based on confidence level
            if confidence < 0.3:
                uncertainty_prefix = "I'm sensing some mixed signals, but "
                base_response = uncertainty_prefix + base_response.lower()
            elif confidence > 0.8:
                certainty_prefix = "I can clearly see that "
                base_response = certainty_prefix + base_response.lower()
            
            # Add personalized elements
            personalized_response = self._personalize_response(base_response, emotion, confidence)
            
            self.logger.debug(f"Generated response for {emotion}: {personalized_response[:50]}...")
            return personalized_response
            
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            return "I'm here to support you. How are you feeling right now?"
    
    def get_recommendations(self, emotion_data: Dict[str, Any], count: int = 3) -> List[str]:
        """
        Get activity recommendations based on detected emotion
        
        Args:
            emotion_data: Emotion detection result
            count: Number of recommendations to return
            
        Returns:
            List of recommended activities
        """
        try:
            emotion = emotion_data.get('emotion', 'neutral').lower()
            confidence = emotion_data.get('confidence', 0.0)
            
            # Get recommendations for the emotion
            available_recommendations = self.activity_recommendations.get(
                emotion, 
                self.activity_recommendations['neutral']
            )
            
            # Select recommendations (randomize to avoid repetition)
            selected_recommendations = random.sample(
                available_recommendations, 
                min(count, len(available_recommendations))
            )
            
            # Add confidence-based modifications
            if confidence > 0.8 and emotion in ['stressed', 'angry', 'anxious']:
                # High confidence negative emotions - add urgent recommendations
                selected_recommendations.insert(0, 
                    "PRIORITY: Consider contacting mission support immediately for additional guidance.")
            
            self.logger.debug(f"Generated {len(selected_recommendations)} recommendations for {emotion}")
            return selected_recommendations
            
        except Exception as e:
            self.logger.error(f"Error generating recommendations: {e}")
            return ["Take a moment to breathe deeply and assess how you're feeling."]
    
    def _personalize_response(self, base_response: str, emotion: str, confidence: float) -> str:
        """Add personalization to base response"""
        
        # Add astronaut-specific context
        space_contexts = [
            "in your unique environment",
            "during this mission",
            "as part of your important work",
            "in the challenging environment of space"
        ]
        
        # Add time-based elements
        current_hour = time.localtime().tm_hour
        if 6 <= current_hour < 12:
            time_context = "this morning"
        elif 12 <= current_hour < 18:
            time_context = "this afternoon"
        elif 18 <= current_hour < 22:
            time_context = "this evening"
        else:
            time_context = "at this late hour"
        
        # Modify response based on emotion severity
        if emotion in ['angry', 'stressed', 'anxious'] and confidence > 0.7:
            base_response += f" Your wellbeing is crucial to mission success, and it's important we address this {time_context}."
        elif emotion in ['happy', 'calm'] and confidence > 0.6:
            base_response += f" This positive state {time_context} is beneficial for both you and your team."
        
        return base_response
    
    def check_escalation_needed(self, emotion_history: List[Dict[str, Any]], 
                              window_size: int = 5) -> Optional[Dict[str, Any]]:
        """
        Check if emotional state requires escalation to mission support
        
        Args:
            emotion_history: List of recent emotion detections
            window_size: Number of recent emotions to analyze
            
        Returns:
            Escalation recommendation if needed, None otherwise
        """
        try:
            if len(emotion_history) < window_size:
                return None
            
            recent_emotions = emotion_history[-window_size:]
            emotions = [entry['emotion'] for entry in recent_emotions]
            confidences = [entry['confidence'] for entry in recent_emotions]
            
            # Check for severe stress pattern
            severe_stress_count = sum(1 for em in emotions 
                                    if em in self.escalation_triggers['severe_stress'])
            
            if severe_stress_count >= window_size * 0.8:  # 80% of recent emotions are severe
                return {
                    'type': 'severe_stress_pattern',
                    'urgency': 'high',
                    'message': 'Persistent high-stress emotions detected. Immediate support recommended.',
                    'contact_mission_control': True
                }
            
            # Check for persistent negative emotions
            negative_count = sum(1 for em in emotions 
                               if em in self.escalation_triggers['persistent_negative'])
            
            if negative_count >= window_size * 0.7:  # 70% negative emotions
                avg_confidence = sum(confidences) / len(confidences)
                if avg_confidence > 0.6:  # High confidence in negative emotions
                    return {
                        'type': 'persistent_negative',
                        'urgency': 'medium',
                        'message': 'Consistent negative emotional patterns. Consider additional support.',
                        'contact_mission_control': False,
                        'recommendations': [
                            "Schedule regular check-ins with crew members",
                            "Increase communication with Earth-based support",
                            "Review and adjust daily routines for better wellbeing"
                        ]
                    }
            
            # Check for isolation concerns (persistent neutral/sad states)
            isolation_emotions = ['neutral', 'sad']
            isolation_count = sum(1 for em in emotions if em in isolation_emotions)
            
            if isolation_count == window_size:  # All recent emotions are neutral/sad
                return {
                    'type': 'isolation_concern',
                    'urgency': 'low',
                    'message': 'Potential isolation patterns detected. Social engagement recommended.',
                    'contact_mission_control': False,
                    'recommendations': [
                        "Increase social interactions with crew members",
                        "Schedule video calls with family/friends on Earth",
                        "Engage in group activities or shared tasks"
                    ]
                }
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error checking escalation: {e}")
            return None
    
    def get_daily_wellness_check(self) -> Dict[str, Any]:
        """Generate daily wellness check-in questions and activities"""
        
        wellness_questions = [
            "How would you rate your overall mood today on a scale of 1-10?",
            "What has been the highlight of your day so far?",
            "Are there any concerns or worries on your mind?",
            "How well did you sleep last night?",
            "What are you looking forward to in the coming days?"
        ]
        
        daily_activities = [
            "Take 5 minutes for mindful breathing or meditation",
            "Do some stretching exercises to maintain physical wellbeing",
            "Record a brief voice note about your day for personal reflection",
            "Look at photos from home or Earth for emotional connection",
            "Practice gratitude by listing three positive things from today"
        ]
        
        return {
            'questions': random.sample(wellness_questions, 3),
            'suggested_activities': random.sample(daily_activities, 2),
            'timestamp': time.time()
        }
    
    def save_conversation_log(self, emotion_data: Dict[str, Any], response: str, 
                           recommendations: List[str]):
        """Save conversation for analysis and improvement"""
        try:
            log_entry = {
                'timestamp': time.time(),
                'emotion_detected': emotion_data,
                'maitri_response': response,
                'recommendations': recommendations
            }
            
            log_file = os.path.join('logs', 'conversations.json')
            
            if os.path.exists(log_file):
                with open(log_file, 'r') as f:
                    conversations = json.load(f)
            else:
                conversations = []
            
            conversations.append(log_entry)
            
            # Keep only last 500 conversations
            conversations = conversations[-500:]
            
            with open(log_file, 'w') as f:
                json.dump(conversations, f, indent=2)
                
        except Exception as e:
            self.logger.error(f"Failed to save conversation log: {e}")
    
    def generate_mission_report(self, emotion_history: List[Dict[str, Any]]) -> str:
        """Generate a summary report of emotional wellbeing patterns"""
        try:
            if not emotion_history:
                return "No emotion data available for report generation."
            
            # Analyze patterns
            emotions = [entry['emotion'] for entry in emotion_history]
            emotion_counts = {}
            for emotion in emotions:
                emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
            dominant_emotion = max(emotion_counts.items(), key=lambda x: x[1])
            total_sessions = len(emotion_history)
            
            # Calculate wellness metrics
            positive_emotions = ['happy', 'calm', 'alert']
            negative_emotions = ['sad', 'angry', 'stressed', 'anxious', 'frustrated']
            
            positive_count = sum(emotion_counts.get(em, 0) for em in positive_emotions)
            negative_count = sum(emotion_counts.get(em, 0) for em in negative_emotions)
            
            positive_ratio = positive_count / total_sessions
            negative_ratio = negative_count / total_sessions
            
            # Generate report
            report = f"""
MAITRI Psychological Wellbeing Report
=====================================

Analysis Period: {total_sessions} emotion detection sessions

Emotional Distribution:
{chr(10).join([f"- {emotion.title()}: {count} sessions ({count/total_sessions*100:.1f}%)" 
               for emotion, count in sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)])}

Wellbeing Summary:
- Positive emotional states: {positive_ratio:.1%} of sessions
- Negative emotional states: {negative_ratio:.1%} of sessions
- Dominant emotional state: {dominant_emotion[0].title()}

Recommendations:
"""
            
            if negative_ratio > 0.6:
                report += "- High frequency of negative emotions detected. Consider additional support resources.\n"
                report += "- Recommend increased check-ins with mission psychology team.\n"
            elif positive_ratio > 0.7:
                report += "- Excellent emotional stability observed throughout monitoring period.\n"
                report += "- Continue current wellness practices and routines.\n"
            else:
                report += "- Balanced emotional patterns with room for wellbeing improvement.\n"
                report += "- Consider implementing additional stress management techniques.\n"
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating mission report: {e}")
            return "Error generating wellbeing report. Please contact mission support."