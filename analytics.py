# Advanced Analytics Module
import numpy as np
from collections import deque
from datetime import datetime, timedelta
from scipy import signal

class AdvancedAnalytics:
    """Advanced health metrics and analytics"""
    
    def __init__(self):
        self.bpm_history = deque(maxlen=500)
        self.stress_history = deque(maxlen=500)
        self.fatigue_history = deque(maxlen=500)
        self.timestamps = deque(maxlen=500)
    
    def record_frame(self, bpm, stress_score, fatigue_level, timestamp=None):
        """Record a frame's data"""
        if timestamp is None:
            timestamp = datetime.now()
        self.bpm_history.append(bpm)
        self.stress_history.append(stress_score)
        self.fatigue_history.append(fatigue_level)
        self.timestamps.append(timestamp)
    
    def calculate_hrv(self):
        """Calculate Heart Rate Variability (HRV) - RMSSD metric"""
        if len(self.bpm_history) < 2:
            return None
        bpm_array = np.array(list(self.bpm_history))
        # Convert BPM to RR intervals (milliseconds between beats)
        rr_intervals = 60000 / (bpm_array + 1e-6)
        # Calculate RMSSD (Root Mean Square of Successive Differences)
        diff = np.diff(rr_intervals)
        hrv_rmssd = np.sqrt(np.mean(diff ** 2))
        return float(hrv_rmssd)
    
    def get_trends(self, window=60):
        """Analyze trends over last N seconds"""
        if len(self.bpm_history) < 2:
            return None
        
        bpm_array = np.array(list(self.bpm_history))
        stress_array = np.array(list(self.stress_history))
        fatigue_array = np.array(list(self.fatigue_history))
        
        # Linear regression to detect trends
        x = np.arange(len(bpm_array))
        
        # HR trend
        hr_slope = np.polyfit(x, bpm_array, 1)[0]
        # Stress trend
        stress_slope = np.polyfit(x, stress_array, 1)[0]
        # Fatigue trend
        fatigue_slope = np.polyfit(x, fatigue_array, 1)[0]
        
        return {
            'hr_trend': 'increasing' if hr_slope > 0.1 else ('decreasing' if hr_slope < -0.1 else 'stable'),
            'stress_trend': 'increasing' if stress_slope > 0.01 else ('decreasing' if stress_slope < -0.01 else 'stable'),
            'fatigue_trend': 'increasing' if fatigue_slope > 0.01 else ('decreasing' if fatigue_slope < -0.01 else 'stable'),
            'hr_slope': float(hr_slope),
            'stress_slope': float(stress_slope),
            'fatigue_slope': float(fatigue_slope)
        }
    
    def get_session_summary(self):
        """Get comprehensive session summary"""
        if len(self.bpm_history) == 0:
            return None
        
        bpm_array = np.array(list(self.bpm_history))
        stress_array = np.array(list(self.stress_history))
        fatigue_array = np.array(list(self.fatigue_history))
        
        summary = {
            'avg_bpm': float(np.mean(bpm_array)),
            'min_bpm': float(np.min(bpm_array)),
            'max_bpm': float(np.max(bpm_array)),
            'std_bpm': float(np.std(bpm_array)),
            'hrv': self.calculate_hrv(),
            'avg_stress': float(np.mean(stress_array)),
            'max_stress': float(np.max(stress_array)),
            'avg_fatigue': float(np.mean(fatigue_array)),
            'max_fatigue': float(np.max(fatigue_array)),
            'session_length_seconds': len(self.bpm_history),
            'trends': self.get_trends()
        }
        
        return summary
    
    def get_health_insights(self):
        """Generate AI insights from session data"""
        if len(self.bpm_history) < 10:
            return ["Insufficient data for insights. Continue recording."]
        
        insights = []
        summary = self.get_session_summary()
        
        # HR insights
        avg_hr = summary['avg_bpm']
        if avg_hr > 100:
            insights.append(f"📈 Elevated heart rate detected (avg {avg_hr:.0f} bpm). Consider relaxation techniques.")
        elif avg_hr < 60:
            insights.append(f"📉 Low heart rate (avg {avg_hr:.0f} bpm). This is normal for relaxation.")
        
        # HRV insights
        hrv = summary['hrv']
        if hrv and hrv > 100:
            insights.append(f"✅ Good heart rate variability ({hrv:.0f}ms). Indicates good parasympathetic tone.")
        elif hrv and hrv < 30:
            insights.append(f"⚠️ Low HRV ({hrv:.0f}ms). May indicate stress or fatigue.")
        
        # Stress insights
        max_stress = summary['max_stress']
        if max_stress > 0.7:
            insights.append("🚨 High stress peaks detected. Practice deep breathing or meditation.")
        
        # Fatigue insights
        max_fatigue = summary['max_fatigue']
        if max_fatigue > 0.8:
            insights.append("😴 Fatigue detected. Take a rest break and hydrate.")
        
        # Trend insights
        trends = summary['trends']
        if trends:
            if trends['stress_trend'] == 'increasing':
                insights.append("📊 Stress is increasing. Take action to manage stress levels.")
            if trends['fatigue_trend'] == 'increasing':
                insights.append("📊 Fatigue is increasing. Consider resting soon.")
        
        if not insights:
            insights.append("✅ All metrics look good! Keep up the healthy habits.")
        
        return insights
    
    def get_wellness_score_breakdown(self):
        """Break down wellness score by component"""
        if len(self.bpm_history) == 0:
            return None
        
        summary = self.get_session_summary()
        avg_hr = summary['avg_bpm']
        avg_stress = summary['avg_stress']
        avg_fatigue = summary['avg_fatigue']
        
        # Component scores (0-100)
        hr_score = 100 - min(50, max(0, abs(avg_hr - 75) / 2.0))  # Optimal at 75 bpm
        stress_score = 100 - (avg_stress * 100)
        fatigue_score = 100 - (avg_fatigue * 100)
        
        # Overall wellness (weighted average)
        overall_wellness = (hr_score * 0.4 + stress_score * 0.35 + fatigue_score * 0.25)
        
        return {
            'hr_component': float(hr_score),
            'stress_component': float(stress_score),
            'fatigue_component': float(fatigue_score),
            'overall_wellness': float(overall_wellness)
        }

# Global analytics instance
analytics = AdvancedAnalytics()
