# Notifications and Alerts Module
from enum import Enum
from datetime import datetime
from collections import deque
from config import (
    HR_HIGH_THRESHOLD, HR_CRITICAL_THRESHOLD,
    FATIGUE_THRESHOLD_WARNING, FATIGUE_THRESHOLD_CRITICAL,
    STRESS_HIGH_THRESHOLD
)

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

class AlertType(Enum):
    HIGH_HR = "high_heart_rate"
    CRITICAL_HR = "critical_heart_rate"
    HIGH_STRESS = "high_stress"
    HIGH_FATIGUE = "high_fatigue"
    CRITICAL_FATIGUE = "critical_fatigue"
    ABNORMAL_PATTERN = "abnormal_pattern"

class Alert:
    def __init__(self, alert_type, message, severity, timestamp=None):
        self.type = alert_type
        self.message = message
        self.severity = severity
        self.timestamp = timestamp or datetime.now()
        self.acknowledged = False
    
    def acknowledge(self):
        self.acknowledged = True

class NotificationManager:
    def __init__(self):
        self.alerts = deque(maxlen=100)  # Keep last 100 alerts
        self.active_alerts = {}  # Track active alerts to avoid duplicates
    
    def check_vitals(self, bpm, stress_level, stress_score, fatigue_level):
        """Check vitals and generate alerts"""
        alerts = []
        
        # Heart rate checks
        if bpm:
            if bpm > HR_CRITICAL_THRESHOLD:
                alert = self._create_alert(
                    AlertType.CRITICAL_HR,
                    f"🚨 CRITICAL: Heart rate extremely elevated ({bpm:.0f} bpm). Seek medical attention!",
                    AlertSeverity.CRITICAL
                )
                alerts.append(alert)
            elif bpm > HR_HIGH_THRESHOLD:
                alert = self._create_alert(
                    AlertType.HIGH_HR,
                    f"⚠️ Warning: Heart rate elevated ({bpm:.0f} bpm). Take a break and relax.",
                    AlertSeverity.WARNING
                )
                alerts.append(alert)
        
        # Stress checks
        if stress_level == 'High':
            alert = self._create_alert(
                AlertType.HIGH_STRESS,
                f"⚠️ High Stress Detected ({stress_score:.2f}). Practice relaxation techniques.",
                AlertSeverity.WARNING
            )
            alerts.append(alert)
        
        # Fatigue checks
        if fatigue_level > FATIGUE_THRESHOLD_CRITICAL:
            alert = self._create_alert(
                AlertType.CRITICAL_FATIGUE,
                "🚨 CRITICAL: Extreme fatigue detected. Stop and rest immediately!",
                AlertSeverity.CRITICAL
            )
            alerts.append(alert)
        elif fatigue_level > FATIGUE_THRESHOLD_WARNING:
            alert = self._create_alert(
                AlertType.HIGH_FATIGUE,
                f"😴 Fatigue Warning: {int(fatigue_level*100)}%. Take a short break.",
                AlertSeverity.WARNING
            )
            alerts.append(alert)
        
        for alert in alerts:
            self.add_alert(alert)
        
        return alerts
    
    def _create_alert(self, alert_type, message, severity):
        """Create a new alert"""
        return Alert(alert_type, message, severity)
    
    def add_alert(self, alert):
        """Add alert to history"""
        # Only add if same type alert not active in last 30 seconds
        if alert.type.value not in self.active_alerts:
            self.alerts.append(alert)
            self.active_alerts[alert.type.value] = alert
        elif (datetime.now() - self.active_alerts[alert.type.value].timestamp).seconds > 30:
            self.alerts.append(alert)
            self.active_alerts[alert.type.value] = alert
    
    def get_active_alerts(self):
        """Get currently active critical/warning alerts"""
        active = [alert for alert in self.alerts 
                  if not alert.acknowledged and 
                  alert.severity in [AlertSeverity.WARNING, AlertSeverity.CRITICAL]]
        return active[-5:]  # Return last 5 active alerts
    
    def get_alert_history(self, limit=20):
        """Get alert history"""
        return list(self.alerts)[-limit:]
    
    def acknowledge_all(self):
        """Acknowledge all active alerts"""
        for alert in self.get_active_alerts():
            alert.acknowledge()
    
    def get_alerts_summary(self):
        """Get summary of alert types"""
        summary = {}
        for alert in self.alerts:
            key = alert.type.value
            summary[key] = summary.get(key, 0) + 1
        return summary

# Global notification manager
notifications = NotificationManager()
