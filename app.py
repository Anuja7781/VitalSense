# VitalSense - Advanced Multi-Page Streamlit Application
import streamlit as st
import cv2
import numpy as np
import time
import os
import uuid
from datetime import datetime
from collections import deque

from config import *
from emotion import EmotionAnalyzer
from fatigue import FatigueAnalyzer
from heart_rate import HeartRateEstimator
from stress import StressEvaluator
from analytics import analytics
from database import db_manager
from notifications import notifications
from report_advanced import ReportGenerator
from ui_components import *
from utils import draw_landmarks, ensure_dirs

# Page config
st.set_page_config(
    page_title="VitalSense",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

ensure_dirs(os.getcwd())
init_page_style()

# Session state initialization
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
    st.session_state.user_name = "User"
    st.session_state.session_active = False
    st.session_state.metrics_history = deque(maxlen=500)
    st.session_state.emotion_counts = {}
    st.session_state.start_time = None

def run_monitor_page():
    """Main monitoring page with real-time health tracking"""
    session_header()
    
    # Create layout: video + metrics on left, controls on right
    col_video_metrics, col_sidebar = st.columns((3, 1.2), gap="large")
    
    with col_sidebar:
        st.subheader("🎮 Controls")
        if not st.session_state.session_active:
            if st.button("▶️ Start Session", use_container_width=True):
                st.session_state.session_active = True
                st.session_state.start_time = datetime.now()
                st.session_state.session_id = str(uuid.uuid4())
                st.session_state.emotion_counts = {}
                analytics.bpm_history.clear()
                analytics.stress_history.clear()
                analytics.fatigue_history.clear()
                db_manager.create_session(st.session_state.session_id, st.session_state.user_name)
                st.rerun()
        else:
            if st.button("⏹️ Stop Session", use_container_width=True):
                st.session_state.session_active = False
                st.rerun()
        
        st.markdown("---")
        st.subheader("📊 Live Metrics")
        
        # Metric display placeholders in sidebar
        metric_hr = st.empty()
        metric_emotion = st.empty()
        metric_fatigue = st.empty()
        metric_stress = st.empty()
        metric_wellness = st.empty()
        metric_blink = st.empty()
    
    with col_video_metrics:
        st.subheader("📹 Live Health Monitor")
        
        # Create sub-columns for video and real-time info
        col_video, col_realtime = st.columns((2, 1), gap="medium")
        
        with col_video:
            video_placeholder = st.empty()
            chart_placeholder = st.empty()
        
        with col_realtime:
            st.write("**🎯 Detection Status**")
            status_placeholder = st.empty()
            face_status = st.empty()
            emotion_debug = st.empty()
            stress_debug = st.empty()
    
    # Initialize analyzers
    emo = EmotionAnalyzer()
    fat = FatigueAnalyzer()
    hr = HeartRateEstimator(buffer_len=250)
    stress_eval = StressEvaluator()
    
    # Video capture
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        st.error("❌ Unable to access webcam. Close other camera apps and refresh.")
        return
    
    frame_count = 0
    emotion, emo_conf = 'neutral', 0.0
    face_detected = False
    
    try:
        while st.session_state.session_active:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Face detection
            landmarks = fat.process_face(rgb)
            face_detected = landmarks is not None
            if landmarks is not None:
                draw_landmarks(frame, landmarks)
            
            # Emotion (every 5 frames for better real-time response)
            if frame_count % 5 == 0:
                try:
                    emotion, emo_conf = emo.analyze(rgb)
                    if emotion != 'neutral':
                        st.session_state.emotion_counts[emotion] = st.session_state.emotion_counts.get(emotion, 0) + 1
                except Exception as e:
                    emotion, emo_conf = ('neutral', 0.0)
            
            frame_count += 1
            
            # Fatigue & stress
            fatigue_level, _ = fat.update(landmarks)
            blink_rate = getattr(fat, 'blink_rate', 0)
            bpm = hr.update(rgb, landmarks) or 70.0
            stress_level, stress_score = stress_eval.evaluate(bpm, blink_rate, emotion)
            
            # Analytics recording
            analytics.record_frame(bpm, stress_score, fatigue_level)
            
            # Wellness calculation (0-100 scale)
            wellness = max(0, min(100, 100 - (stress_score*40 + fatigue_level*30 + max(0, (bpm-75)/50.0)*20)))
            
            # Store metric
            metric_data = {
                'timestamp': datetime.now().isoformat(),
                'bpm': float(bpm),
                'emotion': emotion,
                'emotion_confidence': float(emo_conf),
                'fatigue_level': float(fatigue_level),
                'stress_level': stress_level,
                'stress_score': float(stress_score),
                'wellness': float(wellness),
                'blink_rate': blink_rate
            }
            st.session_state.metrics_history.append(metric_data)
            db_manager.log_metric(st.session_state.session_id, metric_data)
            
            # Check for alerts
            active_alerts = notifications.check_vitals(bpm, stress_level, stress_score, fatigue_level)
            
            # Display frame
            rgb_disp = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            video_placeholder.image(rgb_disp, channels='RGB', use_container_width=True)
            
            # Display detection status
            face_status_text = f"✅ Face: Detected" if face_detected else "❌ Face: Not detected"
            face_status.info(face_status_text)
            
            # Display emotion with debug info
            emotion_display = f"**😊 Emotion**: {emotion.upper()}\n**Confidence**: {emo_conf*100:.1f}%"
            if emo_conf < 0.3:
                emotion_debug.warning(emotion_display)
            else:
                emotion_debug.success(emotion_display)
            
            # Display stress with debug info
            stress_display = f"**Stress**: {stress_level}\n**Score**: {stress_score:.2f}\n**Blink**: {blink_rate:.1f}/min"
            if stress_level == 'High':
                stress_debug.error(stress_display)
            elif stress_level == 'Moderate':
                stress_debug.warning(stress_display)
            else:
                stress_debug.success(stress_display)
            
            # Update metrics in sidebar
            with metric_hr.container():
                st.metric("❤️ Heart Rate", f"{bpm:.0f} BPM", delta=f"{bpm-75:.0f}")
            
            with metric_emotion.container():
                st.metric("😊 Emotion", emotion.capitalize(), delta=f"{emo_conf*100:.0f}%")
            
            with metric_fatigue.container():
                st.metric("😴 Fatigue", f"{int(fatigue_level*100)}%")
            
            with metric_stress.container():
                stress_color = "🔴" if stress_level == 'High' else "🟡" if stress_level == 'Moderate' else "🟢"
                st.metric(f"{stress_color} Stress", stress_level)
            
            with metric_wellness.container():
                st.metric("✨ Wellness", f"{int(wellness)}/100")
            
            with metric_blink.container():
                st.metric("👁️ Blinks", f"{int(blink_rate)}/min")
            
            # Live chart
            times, beats = hr.get_history()
            if len(times) > 1:
                chart_placeholder.plotly_chart(
                    heart_rate_chart(times[-30:], beats[-30:]),
                    use_container_width=True,
                    key=f"chart_{frame_count}"
                )
            
            time.sleep(0.02)  # ~50 FPS
    
    except Exception as e:
        st.error(f"Error: {e}")
    finally:
        cap.release()
            # Note: cv2.destroyAllWindows() not needed in Streamlit (no OpenCV windows)

def run_dashboard_page():
    """Dashboard page with session history and analytics"""
    session_header()
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Total Sessions", len(db_manager.get_sessions()))
    with col2:
        st.metric("Average BPM", "72" if analytics.bpm_history else "--")
    with col3:
        st.metric("Sessions Today", len([s for s in db_manager.get_sessions(limit=100)]))
    
    st.markdown("---")
    
    # Session summary
    if st.session_state.metrics_history and st.session_state.session_active:
        st.subheader("📊 Current Session Analytics")
        
        summary = analytics.get_session_summary()
        if summary:
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Avg Heart Rate", f"{summary['avg_bpm']:.0f} bpm")
            with col2:
                st.metric("HRV (RMSSD)", f"{summary['hrv']:.2f} ms" if summary['hrv'] else "N/A")
            with col3:
                st.metric("Avg Stress", f"{summary['avg_stress']:.2f}")
            with col4:
                st.metric("Avg Fatigue", f"{summary['avg_fatigue']:.0%}")
            
            # Wellness gauge
            wellness_score = analytics.get_wellness_score_breakdown()
            if wellness_score:
                st.plotly_chart(wellness_gauge(wellness_score['overall_wellness']), use_container_width=True)
    
    st.markdown("---")
    
    # Session history
    st.subheader("📋 Recent Sessions")
    sessions = db_manager.get_sessions(limit=10)
    if sessions:
        for session in sessions:
            with st.expander(f"Session {session[1][:8]} - {session[3]}"):
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.write(f"**Avg HR:** {session[7]}")
                with col2:
                    st.write(f"**Stress:** {session[8]}")
                with col3:
                    st.write(f"**Wellness:** {session[11]}")
                with col4:
                    st.write(f"**Duration:** {session[6]}s")

def run_insights_page():
    """AI Health Insights"""
    st.title("🧠 Health Insights & Analysis")
    
    if not st.session_state.metrics_history:
        st.info("Start a session to generate insights.")
        return
    
    st.subheader("✨ AI Generated Insights")
    insights = analytics.get_health_insights()
    for insight in insights:
        alert_box(insight, severity="info")
    
    st.markdown("---")
    
    # Emotion breakdown
    st.subheader("😊 Emotion Analysis")
    if st.session_state.emotion_counts:
        emotion_fig = emotion_distribution(st.session_state.emotion_counts)
        st.plotly_chart(emotion_fig, use_container_width=True)
    
    st.markdown("---")
    
    # Wellness breakdown
    st.subheader("💪 Wellness Components")
    wellness_breakdown = analytics.get_wellness_score_breakdown()
    if wellness_breakdown:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("HR Component", f"{wellness_breakdown['hr_component']:.0f}/100")
        with col2:
            st.metric("Stress Component", f"{wellness_breakdown['stress_component']:.0f}/100")
        with col3:
            st.metric("Fatigue Component", f"{wellness_breakdown['fatigue_component']:.0f}/100")

def run_reports_page():
    """Report generation and export"""
    st.title("📄 Reports & Export")
    
    st.subheader("Generate Report")
    
    if not st.session_state.metrics_history:
        st.warning("No session data available for report generation.")
        return
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📕 Generate PDF"):
            summary = analytics.get_session_summary()
            pdf_path = ReportGenerator.generate_pdf(
                {
                    'user_name': st.session_state.user_name,
                    'duration_seconds': len(st.session_state.metrics_history),
                    'wellness_score': summary['avg_bpm']
                },
                {'insights': analytics.get_health_insights()},
                summary
            )
            with open(pdf_path, 'rb') as f:
                st.download_button("⬇️ Download PDF", f, file_name=os.path.basename(pdf_path), mime="application/pdf")
    
    with col2:
        if st.button("📊 Export CSV"):
            csv_path = ReportGenerator.generate_csv(list(st.session_state.metrics_history))
            with open(csv_path, 'rb') as f:
                st.download_button("⬇️ Download CSV", f, file_name=os.path.basename(csv_path), mime="text/csv")
    
    with col3:
        if st.button("📦 Export JSON"):
            summary = analytics.get_session_summary()
            json_path = ReportGenerator.generate_json(
                {'session_id': st.session_state.session_id},
                summary
            )
            with open(json_path, 'rb') as f:
                st.download_button("⬇️ Download JSON", f, file_name=os.path.basename(json_path), mime="application/json")

def run_settings_page():
    """Settings and configuration"""
    st.title("⚙️ Settings & Configuration")
    
    st.subheader("👤 User Profile")
    user_name = st.text_input("User Name", value=st.session_state.user_name)
    if user_name != st.session_state.user_name:
        st.session_state.user_name = user_name
    
    st.subheader("🎯 Thresholds")
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**High HR Threshold:** {HR_HIGH_THRESHOLD} bpm")
        st.write(f"**Fatigue Warning:** {FATIGUE_THRESHOLD_WARNING:.0%}")
    with col2:
        st.write(f"**Critical HR Threshold:** {HR_CRITICAL_THRESHOLD} bpm")
        st.write(f"**High Stress Threshold:** {STRESS_HIGH_THRESHOLD:.2f}")
    
    st.subheader("🔔 Notifications")
    notifications_enabled = st.checkbox("Enable Alerts", value=True)
    st.write(f"Status: {'✅ Enabled' if notifications_enabled else '❌ Disabled'}")
    
    st.markdown("---")
    
    st.subheader("📊 Data Management")
    if st.button("Clear Session Data"):
        st.session_state.metrics_history.clear()
        st.session_state.emotion_counts = {}
        st.success("Session data cleared.")
    
    st.subheader("ℹ️ About")
    st.write(f"**{APP_NAME}** v{APP_VERSION}")
    st.write(f"**Description:** {APP_DESCRIPTION}")
    st.write("Made with ❤️ for your health")

# Main navigation
st.sidebar.title("🧭 Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["🏥 Monitor", "📈 Dashboard", "🧠 Insights", "📄 Reports", "⚙️ Settings"],
    index=0
)

if page == "🏥 Monitor":
    run_monitor_page()
elif page == "📈 Dashboard":
    run_dashboard_page()
elif page == "🧠 Insights":
    run_insights_page()
elif page == "📄 Reports":
    run_reports_page()
elif page == "⚙️ Settings":
    run_settings_page()

footer()
