# Database Module for VitalSense - SQLite session storage
import sqlite3
import json
from datetime import datetime
import os
from config import DB_PATH

class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self.init_db()
    
    def init_db(self):
        """Initialize database with tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sessions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                user_name TEXT,
                start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                end_time TIMESTAMP,
                duration_seconds INTEGER,
                avg_heart_rate REAL,
                avg_stress_level TEXT,
                avg_fatigue REAL,
                avg_emotion TEXT,
                wellness_score REAL,
                notes TEXT
            )
        ''')
        
        # Metrics table (per-frame data)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                heart_rate REAL,
                emotion TEXT,
                emotion_confidence REAL,
                fatigue_level REAL,
                stress_level TEXT,
                stress_score REAL,
                wellness_score REAL,
                blink_rate REAL,
                FOREIGN KEY(session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        # Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                alert_type TEXT,
                message TEXT,
                severity TEXT,
                FOREIGN KEY(session_id) REFERENCES sessions(session_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_session(self, session_id, user_name="User"):
        """Create a new session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO sessions (session_id, user_name) VALUES (?, ?)',
                (session_id, user_name)
            )
            conn.commit()
            return True
        except Exception as e:
            print(f"Error creating session: {e}")
            return False
        finally:
            conn.close()
    
    def log_metric(self, session_id, metric_data):
        """Log a frame's metrics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO metrics 
                (session_id, heart_rate, emotion, emotion_confidence, 
                 fatigue_level, stress_level, stress_score, wellness_score, blink_rate)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id,
                metric_data.get('bpm'),
                metric_data.get('emotion'),
                metric_data.get('emotion_confidence'),
                metric_data.get('fatigue_level'),
                metric_data.get('stress_level'),
                metric_data.get('stress_score'),
                metric_data.get('wellness'),
                metric_data.get('blink_rate', 0)
            ))
            conn.commit()
        except Exception as e:
            print(f"Error logging metric: {e}")
        finally:
            conn.close()
    
    def log_alert(self, session_id, alert_type, message, severity="warning"):
        """Log an alert"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO alerts (session_id, alert_type, message, severity)
                VALUES (?, ?, ?, ?)
            ''', (session_id, alert_type, message, severity))
            conn.commit()
        except Exception as e:
            print(f"Error logging alert: {e}")
        finally:
            conn.close()
    
    def end_session(self, session_id, summary):
        """End a session with summary data"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        try:
            cursor.execute('''
                UPDATE sessions SET 
                end_time = CURRENT_TIMESTAMP,
                duration_seconds = ?,
                avg_heart_rate = ?,
                avg_stress_level = ?,
                avg_fatigue = ?,
                avg_emotion = ?,
                wellness_score = ?
                WHERE session_id = ?
            ''', (
                summary.get('duration'),
                summary.get('avg_bpm'),
                summary.get('avg_stress'),
                summary.get('avg_fatigue'),
                summary.get('dominant_emotion'),
                summary.get('wellness'),
                session_id
            ))
            conn.commit()
        except Exception as e:
            print(f"Error ending session: {e}")
        finally:
            conn.close()
    
    def get_sessions(self, limit=50):
        """Get recent sessions"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM sessions ORDER BY start_time DESC LIMIT ?
        ''', (limit,))
        sessions = cursor.fetchall()
        conn.close()
        return sessions
    
    def get_session_metrics(self, session_id):
        """Get all metrics for a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM metrics WHERE session_id = ? ORDER BY timestamp
        ''', (session_id,))
        metrics = cursor.fetchall()
        conn.close()
        return metrics
    
    def get_session_alerts(self, session_id):
        """Get all alerts for a session"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM alerts WHERE session_id = ? ORDER BY timestamp DESC
        ''', (session_id,))
        alerts = cursor.fetchall()
        conn.close()
        return alerts
    
    def get_user_stats(self, user_name, days=7):
        """Get user statistics over time"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                AVG(avg_heart_rate) as avg_hr,
                AVG(avg_fatigue) as avg_fatigue,
                AVG(wellness_score) as avg_wellness,
                COUNT(*) as session_count
            FROM sessions
            WHERE user_name = ? AND start_time > datetime('now', '-' || ? || ' days')
        ''', (user_name, days))
        stats = cursor.fetchone()
        conn.close()
        return stats

# Initialize global database manager
db_manager = DatabaseManager()
