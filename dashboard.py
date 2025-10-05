"""
Streamlit Dashboard for MAITRI
Interactive web interface for emotion detection and system responses
"""

import streamlit as st
import cv2
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import json
import os
import time
import threading
from typing import Dict, Any, List

# Import MAITRI modules
try:
    from video_emotion import VideoEmotionDetector
    from voice_emotion import VoiceEmotionDetector
    from fusion_engine import EmotionFusionEngine
    from dialogue_engine import DialogueEngine
except ImportError as e:
    st.error(f"Failed to import MAITRI modules: {e}")


class MAITRIDashboard:
    """Streamlit dashboard for MAITRI emotion monitoring system"""
    
    def __init__(self):
        """Initialize dashboard components"""
        self.setup_page_config()
        self.initialize_session_state()
        self.load_components()
        
        # Thread-safe monitoring variables
        self.monitoring_active = False
        self.latest_frame_data = None
        self.monitoring_thread = None
        self.monitoring_start_time = None
    
    def setup_page_config(self):
        """Configure Streamlit page settings"""
        st.set_page_config(
            page_title="MAITRI - Astronaut Well-being Monitor",
            page_icon="M",
            layout="wide",
            initial_sidebar_state="expanded"
        )
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables"""
        if 'emotion_history' not in st.session_state:
            st.session_state.emotion_history = []
        if 'monitoring_active' not in st.session_state:
            st.session_state.monitoring_active = False
        if 'last_analysis_time' not in st.session_state:
            st.session_state.last_analysis_time = None
        if 'current_emotion' not in st.session_state:
            st.session_state.current_emotion = None
        if 'alerts' not in st.session_state:
            st.session_state.alerts = []
        if 'live_monitoring_thread' not in st.session_state:
            st.session_state.live_monitoring_thread = None
        if 'latest_frame_data' not in st.session_state:
            st.session_state.latest_frame_data = None
        if 'monitoring_start_time' not in st.session_state:
            st.session_state.monitoring_start_time = None
    
    def load_components(self):
        """Load MAITRI components with error handling"""
        try:
            self.video_detector = VideoEmotionDetector()
            self.voice_detector = VoiceEmotionDetector()
            self.fusion_engine = EmotionFusionEngine()
            self.dialogue_engine = DialogueEngine()
            
            self.components_loaded = True
            
        except Exception as e:
            st.error(f"Failed to load MAITRI components: {e}")
            st.error("Please ensure all dependencies are installed.")
            self.components_loaded = False
    
    def run(self):
        """Main dashboard application"""
        if not self.components_loaded:
            st.stop()
        
        self.render_header()
        self.render_sidebar()
        self.render_main_content()
        self.render_footer()
    
    def render_header(self):
        """Render dashboard header"""
        st.title("MAITRI - AI Assistant for Astronaut Well-being")
        st.markdown("*Monitoring Psychological & Physical Well-Being of Space Crew*")
        
        # Status indicators
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            camera_available = self.video_detector.camera_available
            camera_status = "Connected" if camera_available else "Simulation Mode"
            status_color = "🟢" if camera_available else "�"
            st.metric("Camera Status", f"{status_color} {camera_status}")
        
        with col2:
            mic_available = self.voice_detector.test_microphone()
            mic_status = "Available" if mic_available else "Simulation Mode"
            status_color = "�" if mic_available else "🟡"
            st.metric("Microphone Status", f"{status_color} {mic_status}")
        
        with col3:
            monitoring_status = "🟢 Active" if st.session_state.monitoring_active else "🔴 Inactive"
            st.metric("Monitoring Status", monitoring_status)
        
        with col4:
            session_count = len(st.session_state.emotion_history)
            st.metric("Sessions Recorded", session_count)
    
    def render_sidebar(self):
        """Render sidebar controls"""
        with st.sidebar:
            st.header("🎛️ Control Panel")
            
            # Monitoring controls
            st.subheader("Emotion Monitoring")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("▶️ Start Monitoring", disabled=st.session_state.monitoring_active):
                    self.start_monitoring()
            
            with col2:
                if st.button("⏹️ Stop Monitoring", disabled=not st.session_state.monitoring_active):
                    self.stop_monitoring()
            
            # Single analysis
            st.subheader("Single Analysis")
            if st.button("📸 Analyze Current State"):
                self.run_single_analysis()
            
            # Settings
            st.subheader("Settings")
            
            video_weight = st.slider("Video Weight", 0.0, 1.0, 0.6, 0.1)
            voice_weight = 1.0 - video_weight
            st.write(f"Voice Weight: {voice_weight:.1f}")
            
            if st.button("Update Fusion Weights"):
                self.fusion_engine.update_weights(video_weight, voice_weight)
                st.success("Fusion weights updated!")
            
            # Data management
            st.subheader("Data Management")
            
            if st.button("Export Session Data"):
                self.export_session_data()
            
            if st.button("Clear History"):
                if st.button("Confirm Clear", key="confirm_clear"):
                    st.session_state.emotion_history = []
                    st.success("History cleared!")
            
            # Emergency controls
            st.subheader("🚨 Emergency")
            
            if st.button("Contact Mission Control", type="primary"):
                self.trigger_emergency_contact()
    
    def render_main_content(self):
        """Render main dashboard content"""
        
        # Current status section
        self.render_current_status()
        
        st.divider()
        
        # Tabbed interface
        tab1, tab2, tab3, tab4 = st.tabs(["Live Monitoring", "Analytics", "AI Response", "Reports"])
        
        with tab1:
            self.render_live_monitoring_tab()
        
        with tab2:
            self.render_analytics_tab()
        
        with tab3:
            self.render_ai_response_tab()
        
        with tab4:
            self.render_reports_tab()
    
    def render_current_status(self):
        """Render current emotional state status"""
        st.subheader("Current Emotional State")
        
        if st.session_state.current_emotion:
            emotion_data = st.session_state.current_emotion
            
            col1, col2, col3 = st.columns([2, 1, 1])
            
            with col1:
                # Emotion display
                emotion = emotion_data.get('emotion', 'Unknown').title()
                confidence = emotion_data.get('confidence', 0.0)
                
                # Color based on emotion
                emotion_colors = {
                    'happy': 'green', 'calm': 'blue', 'neutral': 'gray',
                    'sad': 'orange', 'angry': 'red', 'stressed': 'red',
                    'anxious': 'orange', 'frustrated': 'red', 'alert': 'blue'
                }
                color = emotion_colors.get(emotion.lower(), 'gray')
                
                st.markdown(f"### :{color}[{emotion}] ({confidence:.1%} confidence)")
                
                # Confidence bar
                st.progress(confidence)
            
            with col2:
                # Last updated
                if st.session_state.last_analysis_time:
                    time_str = st.session_state.last_analysis_time.strftime("%H:%M:%S")
                    st.metric("Last Updated", time_str)
            
            with col3:
                # Wellness score
                wellness_score = self.calculate_wellness_score(emotion_data)
                st.metric("Wellness Score", f"{wellness_score}/10")
        
        else:
            st.info("No emotion data available. Start monitoring or run a single analysis.")
    
    def render_live_monitoring_tab(self):
        """Render live monitoring interface"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("Live Camera Feed")
            
            # Camera feed and emotion detection area
            camera_placeholder = st.empty()
            
            if st.session_state.monitoring_active:
                # Sync monitoring state
                if not self.monitoring_active:
                    self.monitoring_active = True
                    self.monitoring_start_time = time.time()
                
                # Start monitoring thread if not already running
                if self.monitoring_thread is None or not self.monitoring_thread.is_alive():
                    self.monitoring_thread = threading.Thread(
                        target=self.continuous_monitoring_worker,
                        daemon=True
                    )
                    self.monitoring_thread.start()
                
                # Sync pending data with session state
                self._sync_monitoring_data_to_session_state()
                
                # Display current frame data
                with camera_placeholder.container():
                    if self.latest_frame_data:
                        frame_data = self.latest_frame_data
                        
                        # Display status
                        if frame_data.get('simulated', False):
                            st.warning("Camera not available - Running in simulation mode")
                        else:
                            st.success("Live camera feed active")
                        
                        # Display the frame
                        st.image(
                            frame_data['frame'], 
                            caption=f"Live Feed - Detected: {frame_data['emotion'].title()} ({frame_data['confidence']:.2f})", 
                            use_container_width=True
                        )
                        
                        # Display real-time emotion metrics
                        emotion_col1, emotion_col2, emotion_col3 = st.columns(3)
                        
                        with emotion_col1:
                            st.metric("Current Emotion", frame_data['emotion'].title())
                        
                        with emotion_col2:
                            st.metric("Confidence", f"{frame_data['confidence']:.2f}")
                        
                        with emotion_col3:
                            status = "Detected" if frame_data['face_detected'] else "Not Detected"
                            st.metric("Face Status", status)
                        
                        # Show monitoring duration
                        if self.monitoring_start_time:
                            duration = time.time() - self.monitoring_start_time
                            st.info(f"Monitoring active for: {int(duration//60)}m {int(duration%60)}s")
                        
                        # Update session state with current emotion
                        st.session_state.current_emotion = {
                            'emotion': frame_data['emotion'],
                            'confidence': frame_data['confidence'],
                            'face_detected': frame_data['face_detected'],
                            'timestamp': frame_data['timestamp']
                        }
                        
                    else:
                        st.info("Initializing live monitoring...")
                        st.spinner("Starting camera feed...")
                
                # Check for monitoring errors
                if hasattr(self, 'monitoring_error'):
                    st.error(self.monitoring_error)
                    del self.monitoring_error
                
                # Auto-refresh button (user can click to update manually)
                if st.button("🔄 Refresh Feed"):
                    pass  # Just causes a rerun to update display
            else:
                with camera_placeholder.container():
                    if self.video_detector.camera_available:
                        st.info("Camera ready - Start monitoring to begin live emotion detection")
                        st.image("data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQwIiBoZWlnaHQ9IjQ4MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZjBmMGYwIiBzdHJva2U9IiNjY2MiLz48dGV4dCB4PSI1MCUiIHk9IjQ1JSIgZm9udC1zaXplPSIxOCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkNhbWVyYSBSZWFkeTwvdGV4dD48dGV4dCB4PSI1MCUiIHk9IjU1JSIgZm9udC1zaXplPSIxNCIgdGV4dC1hbmNob3I9Im1pZGRsZSIgZHk9Ii4zZW0iPkNsaWNrIFN0YXJ0IE1vbml0b3Jpbmc8L3RleHQ+PC9zdmc+", caption="Camera Ready")
                    else:
                        st.info("Camera not detected - System will use simulation mode when monitoring starts")
                        st.image("data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iNjQwIiBoZWlnaHQ9IjQ4MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48cmVjdCB3aWR0aD0iMTAwJSIgaGVpZ2h0PSIxMDAlIiBmaWxsPSIjZmZmIiBzdHJva2U9IiNjY2MiIHN0cm9rZS13aWR0aD0iMiIgc3Ryb2tlLWRhc2hhcnJheT0iNSw1Ii8+PHRleHQgeD0iNTAlIiB5PSI0NSUiIGZvbnQtc2l6ZT0iMTgiIHRleHQtYW5jaG9yPSJtaWRkbGUiIGR5PSIuM2VtIj5TaW11bGF0aW9uIE1vZGU8L3RleHQ+PHRleHQgeD0iNTAlIiB5PSI1NSUiIGZvbnQtc2l6ZT0iMTQiIHRleXQtYW5jaG9yPSJtaWRkbGUiIGR5PSIuM2VtIj5DYW1lcmEgTm90IEF2YWlsYWJsZTwvdGV4dD48L3N2Zz4=", caption="Simulation Mode Available")
        
        with col2:
            st.subheader("Manual Controls")
            
            # Manual frame capture when not monitoring
            if not st.session_state.monitoring_active:
                if st.button("📷 Capture Frame & Analyze"):
                    try:
                        frame_data = self.video_detector.capture_frame_with_emotion()
                        
                        # Update session state with captured data
                        st.session_state.current_emotion = {
                            'emotion': frame_data['emotion'],
                            'confidence': frame_data['confidence'],
                            'face_detected': frame_data['face_detected'],
                            'timestamp': frame_data['timestamp']
                        }
                        
                        # Add to history
                        emotion_entry = {
                            'timestamp': frame_data['timestamp'],
                            'emotion': frame_data['emotion'],
                            'confidence': frame_data['confidence'],
                            'video_emotion': frame_data['emotion'],
                            'voice_emotion': 'neutral'  # Default for manual capture
                        }
                        st.session_state.emotion_history.append(emotion_entry)
                        
                        mode_text = "simulation" if frame_data.get('simulated', False) else "camera"
                        self.add_alert(f"Manual analysis completed using {mode_text}: {frame_data['emotion'].title()}", "info")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Capture failed: {e}")
            
            st.subheader("Audio Analysis")
            
            if st.button("Record Voice Sample"):
                self.record_voice_sample()
            
            st.subheader("Alerts & Notifications")
            
            if st.session_state.alerts:
                for alert in st.session_state.alerts[-5:]:  # Show last 5 alerts
                    alert_type = alert.get('type', 'info')
                    alert_msg = alert.get('message', '')
                    timestamp = alert.get('timestamp', '')
                    
                    if alert_type == 'warning':
                        st.warning(f"WARNING: {alert_msg} ({timestamp})")
                    elif alert_type == 'error':
                        st.error(f"🚨 {alert_msg} ({timestamp})")
                    else:
                        st.info(f"ℹ️ {alert_msg} ({timestamp})")
            else:
                st.success("No alerts - All systems normal")
    
    def render_analytics_tab(self):
        """Render analytics and data visualization"""
        if not st.session_state.emotion_history:
            st.info("No emotion data available for analysis. Start monitoring to collect data.")
            return
        
        # Emotion trends over time
        st.subheader("Emotion Trends Over Time")
        
        df = pd.DataFrame(st.session_state.emotion_history)
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        
        # Emotion timeline
        fig_timeline = px.scatter(df, x='datetime', y='emotion', color='confidence',
                                 size='confidence', hover_data=['confidence'],
                                 title="Emotion Detection Timeline")
        fig_timeline.update_layout(height=400)
        st.plotly_chart(fig_timeline, use_container_width=True)
        
        # Emotion distribution
        col1, col2 = st.columns(2)
        
        with col1:
            emotion_counts = df['emotion'].value_counts()
            fig_pie = px.pie(values=emotion_counts.values, names=emotion_counts.index,
                            title="Emotion Distribution")
            st.plotly_chart(fig_pie, use_container_width=True)
        
        with col2:
            # Confidence levels over time
            fig_confidence = px.line(df, x='datetime', y='confidence',
                                   title="Confidence Levels Over Time")
            fig_confidence.update_layout(height=300)
            st.plotly_chart(fig_confidence, use_container_width=True)
        
        # Wellness trends
        st.subheader("Wellness Trends")
        
        wellness_scores = [self.calculate_wellness_score({'emotion': row['emotion'], 'confidence': row['confidence']}) 
                          for _, row in df.iterrows()]
        df['wellness_score'] = wellness_scores
        
        fig_wellness = px.line(df, x='datetime', y='wellness_score',
                              title="Wellness Score Trend")
        fig_wellness.add_hline(y=7, line_dash="dash", line_color="green", 
                              annotation_text="Target Wellness Level")
        st.plotly_chart(fig_wellness, use_container_width=True)
    
    def render_ai_response_tab(self):
        """Render AI response and recommendations"""
        if not st.session_state.current_emotion:
            st.info("No current emotion data available. Run an analysis to see AI responses.")
            return
        
        emotion_data = st.session_state.current_emotion
        
        # Generate response and recommendations
        response = self.dialogue_engine.generate_response(emotion_data)
        recommendations = self.dialogue_engine.get_recommendations(emotion_data, count=4)
        
        # Display AI response
        st.subheader("🤖 MAITRI Response")
        st.markdown(f"### {response}")
        
        # Display recommendations
        st.subheader("Personalized Recommendations")
        
        for i, rec in enumerate(recommendations, 1):
            st.markdown(f"**{i}.** {rec}")
        
        # Check for escalation needs
        if len(st.session_state.emotion_history) >= 5:
            escalation = self.dialogue_engine.check_escalation_needed(st.session_state.emotion_history)
            
            if escalation:
                urgency = escalation.get('urgency', 'low')
                message = escalation.get('message', '')
                
                if urgency == 'high':
                    st.error(f"🚨 URGENT: {message}")
                elif urgency == 'medium':
                    st.warning(f"ATTENTION: {message}")
                else:
                    st.info(f"ℹ️ NOTICE: {message}")
        
        # Daily wellness check
        st.subheader("Daily Wellness Check")
        
        wellness_check = self.dialogue_engine.get_daily_wellness_check()
        
        st.write("**Check-in Questions:**")
        for question in wellness_check['questions']:
            st.write(f"• {question}")
        
        st.write("**Suggested Activities:**")
        for activity in wellness_check['suggested_activities']:
            st.write(f"• {activity}")
    
    def render_reports_tab(self):
        """Render reports and summaries"""
        st.subheader("Mission Wellbeing Report")
        
        if not st.session_state.emotion_history:
            st.info("No data available for report generation.")
            return
        
        # Generate mission report
        report = self.dialogue_engine.generate_mission_report(st.session_state.emotion_history)
        
        # Display report in a code block for better formatting
        st.code(report, language=None)
        
        # Summary statistics
        st.subheader("Summary Statistics")
        
        df = pd.DataFrame(st.session_state.emotion_history)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_sessions = len(df)
            st.metric("Total Sessions", total_sessions)
        
        with col2:
            avg_confidence = df['confidence'].mean() if len(df) > 0 else 0
            st.metric("Average Confidence", f"{avg_confidence:.1%}")
        
        with col3:
            dominant_emotion = df['emotion'].mode().iloc[0] if len(df) > 0 else "N/A"
            st.metric("Dominant Emotion", dominant_emotion.title())
        
        with col4:
            avg_wellness = np.mean([self.calculate_wellness_score({'emotion': row['emotion'], 'confidence': row['confidence']}) 
                                   for _, row in df.iterrows()]) if len(df) > 0 else 0
            st.metric("Average Wellness", f"{avg_wellness:.1f}/10")
        
        # Export options
        st.subheader("📤 Export Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("Download CSV Report"):
                csv_data = df.to_csv(index=False)
                st.download_button("Download CSV", csv_data, "maitri_emotion_data.csv", "text/csv")
        
        with col2:
            if st.button("Download JSON Report"):
                json_data = json.dumps(st.session_state.emotion_history, indent=2)
                st.download_button("Download JSON", json_data, "maitri_emotion_data.json", "application/json")
    
    def render_footer(self):
        """Render dashboard footer"""
        st.divider()
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown(
                "<div style='text-align: center; color: gray;'>"
                "MAITRI - AI Assistant for Astronaut Well-being | "
                "Built for Space Mission Psychological Support"
                "</div>",
                unsafe_allow_html=True
            )
    
    def start_monitoring(self):
        """Start continuous emotion monitoring"""
        st.session_state.monitoring_active = True
        self.monitoring_active = True
        self.monitoring_start_time = time.time()
        
        camera_status = "with camera" if self.video_detector.camera_available else "in simulation mode"
        self.add_alert(f"Continuous monitoring started {camera_status}", "info")
        st.rerun()
    
    def stop_monitoring(self):
        """Stop continuous emotion monitoring"""
        st.session_state.monitoring_active = False
        self.monitoring_active = False
        
        # Clean up monitoring thread and data
        self.monitoring_thread = None
        self.latest_frame_data = None
        self.monitoring_start_time = None
        
        # Clear any pending data
        if hasattr(self, 'pending_history_entries'):
            self.pending_history_entries = []
        
        self.add_alert("Continuous monitoring stopped", "info")
        st.rerun()
    
    def run_single_analysis(self):
        """Run a single emotion analysis"""
        with st.spinner("Analyzing current emotional state..."):
            try:
                # Simulate emotion detection
                video_emotion = self.video_detector.detect_emotion()
                
                # For demo purposes, we'll use simulated voice emotion
                voice_emotion = self.voice_detector._simulate_voice_emotion()
                
                # Fuse emotions
                fused_emotion = self.fusion_engine.fuse_emotions(video_emotion, voice_emotion)
                
                # Update session state
                st.session_state.current_emotion = fused_emotion
                st.session_state.last_analysis_time = datetime.now()
                
                # Add to history
                emotion_entry = {
                    'timestamp': time.time(),
                    'emotion': fused_emotion['emotion'],
                    'confidence': fused_emotion['confidence'],
                    'video_emotion': video_emotion['emotion'],
                    'voice_emotion': voice_emotion['emotion']
                }
                st.session_state.emotion_history.append(emotion_entry)
                
                # Save conversation log
                response = self.dialogue_engine.generate_response(fused_emotion)
                recommendations = self.dialogue_engine.get_recommendations(fused_emotion)
                self.dialogue_engine.save_conversation_log(fused_emotion, response, recommendations)
                
                self.add_alert(f"Analysis completed: {fused_emotion['emotion'].title()}", "info")
                st.success("Emotion analysis completed!")
                st.rerun()
                
            except Exception as e:
                self.add_alert(f"Analysis failed: {str(e)}", "error")
                st.error(f"Analysis failed: {e}")
    
    def record_voice_sample(self):
        """Record and analyze voice sample"""
        with st.spinner("Recording voice sample..."):
            try:
                # For demo purposes, simulate voice recording
                voice_emotion = self.voice_detector._simulate_voice_emotion()
                
                self.add_alert(f"Voice analysis: {voice_emotion['emotion'].title()}", "info")
                st.success(f"Voice emotion detected: {voice_emotion['emotion'].title()}")
                
            except Exception as e:
                self.add_alert(f"Voice recording failed: {str(e)}", "error")
                st.error(f"Voice recording failed: {e}")
    
    def calculate_wellness_score(self, emotion_data: Dict[str, Any]) -> float:
        """Calculate wellness score from emotion data"""
        emotion = emotion_data.get('emotion', 'neutral')
        confidence = emotion_data.get('confidence', 0.0)
        
        # Base scores for different emotions (1-10 scale)
        emotion_scores = {
            'happy': 9, 'calm': 8, 'alert': 7, 'neutral': 6,
            'frustrated': 4, 'sad': 3, 'anxious': 3, 'angry': 2, 'stressed': 2
        }
        
        base_score = emotion_scores.get(emotion, 6)
        
        # Adjust based on confidence (higher confidence in positive emotions = higher score)
        if emotion in ['happy', 'calm', 'alert']:
            wellness_score = base_score + (confidence * 1)
        else:
            wellness_score = base_score - (confidence * 1)
        
        return max(1, min(10, wellness_score))
    
    def add_alert(self, message: str, alert_type: str = "info"):
        """Add alert to session state"""
        alert = {
            'message': message,
            'type': alert_type,
            'timestamp': datetime.now().strftime("%H:%M:%S")
        }
        st.session_state.alerts.append(alert)
        
        # Keep only last 20 alerts
        st.session_state.alerts = st.session_state.alerts[-20:]
    
    def export_session_data(self):
        """Export session data to file"""
        try:
            if not st.session_state.emotion_history:
                st.warning("No data to export")
                return
            
            # Create export data
            export_data = {
                'export_timestamp': datetime.now().isoformat(),
                'total_sessions': len(st.session_state.emotion_history),
                'emotion_history': st.session_state.emotion_history,
                'current_emotion': st.session_state.current_emotion
            }
            
            # Save to JSON
            filename = f"maitri_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            filepath = os.path.join('data', filename)
            
            os.makedirs('data', exist_ok=True)
            
            with open(filepath, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            self.add_alert(f"Data exported to {filename}", "info")
            st.success(f"Data exported to {filepath}")
            
        except Exception as e:
            self.add_alert(f"Export failed: {str(e)}", "error")
            st.error(f"Export failed: {e}")
    
    def trigger_emergency_contact(self):
        """Trigger emergency contact protocol"""
        st.error("EMERGENCY PROTOCOL ACTIVATED")
        st.error("Mission Control has been notified of your request for assistance.")
        st.info("Please remain calm. Support personnel will contact you shortly.")
        
        self.add_alert("Emergency contact protocol activated", "error")
        
        # In a real system, this would trigger actual emergency protocols
    
    def _sync_monitoring_data_to_session_state(self):
        """Sync monitoring data from thread to session state (called from main thread)"""
        try:
            # Add pending history entries to session state
            if hasattr(self, 'pending_history_entries') and self.pending_history_entries:
                st.session_state.emotion_history.extend(self.pending_history_entries)
                self.pending_history_entries = []
                
        except Exception as e:
            st.error(f"Error syncing monitoring data: {e}")
    
    def continuous_monitoring_worker(self):
        """Background worker for continuous monitoring without blocking UI"""
        try:
            last_history_update = time.time()
            
            while self.monitoring_active:
                # Capture frame and analyze emotion
                frame_data = self.video_detector.capture_frame_with_emotion()
                
                # Update instance variables (thread-safe)
                self.latest_frame_data = frame_data
                
                # Add to emotion history every 5 seconds to avoid too much data
                current_time = time.time()
                if current_time - last_history_update > 5:
                    emotion_entry = {
                        'timestamp': frame_data['timestamp'],
                        'emotion': frame_data['emotion'],
                        'confidence': frame_data['confidence'],
                        'video_emotion': frame_data['emotion'],
                        'voice_emotion': 'neutral'  # For live monitoring
                    }
                    
                    # Store for later addition to session state (done in main thread)
                    if not hasattr(self, 'pending_history_entries'):
                        self.pending_history_entries = []
                    self.pending_history_entries.append(emotion_entry)
                    last_history_update = current_time
                
                # Sleep for smooth frame rate (approximately 2 FPS)
                time.sleep(0.5)
                
        except Exception as e:
            # Store error for display in main thread
            self.monitoring_error = f"Monitoring thread error: {str(e)}"


def run_dashboard():
    """Run the MAITRI dashboard"""
    dashboard = MAITRIDashboard()
    dashboard.run()


if __name__ == "__main__":
    run_dashboard()