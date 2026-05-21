# VitalSense Configuration Module
import os

# App Config
APP_NAME = "VitalSense"
APP_VERSION = "2.0.0"
APP_DESCRIPTION = "AI-Powered Contactless Health Monitoring System"

# Thresholds & Ranges
RESTING_HR_MIN = 60
RESTING_HR_MAX = 100
HR_HIGH_THRESHOLD = 110
HR_CRITICAL_THRESHOLD = 140

NORMAL_BLINK_RATE = (12, 20)  # blinks per minute
HIGH_BLINK_RATE = 25

FATIGUE_THRESHOLD_WARNING = 0.6
FATIGUE_THRESHOLD_CRITICAL = 0.8

STRESS_LOW_THRESHOLD = 0.35
STRESS_HIGH_THRESHOLD = 0.65

# Processing
EMOTION_UPDATE_FREQUENCY = 10  # frames
BUFFER_SIZE = 300  # signal buffer
MIN_FACE_DETECTION_CONFIDENCE = 0.5

# UI Theme
DARK_BG = "#0b1020"
LIGHT_TEXT = "#e6eef8"
PRIMARY_COLOR = "#00FFAA"
SECONDARY_COLOR = "#FF6B9D"
WARNING_COLOR = "#FFB84D"
CRITICAL_COLOR = "#FF4444"

# Directories
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
MODELS_DIR = os.path.join(BASE_DIR, "models")
LOGS_DIR = os.path.join(BASE_DIR, "logs")
DB_PATH = os.path.join(DATA_DIR, "vitalsense.db")

# Ensure directories exist
for d in [DATA_DIR, REPORTS_DIR, MODELS_DIR, LOGS_DIR]:
    os.makedirs(d, exist_ok=True)

# Recommendations based on metrics
WELLNESS_RECOMMENDATIONS = {
    "high": [
        "✅ Great! Your vitals are looking excellent.",
        "Continue maintaining your healthy lifestyle.",
        "Consider exercise to boost overall wellness."
    ],
    "moderate": [
        "⚠️ Your stress levels are moderately elevated.",
        "Try relaxation techniques like deep breathing.",
        "Ensure you're getting enough rest and hydration."
    ],
    "low": [
        "🚨 Your wellness score is low.",
        "Please take a break and relax.",
        "Consider consulting a healthcare professional if symptoms persist."
    ]
}

STRESS_RECOMMENDATIONS = {
    "Low": "You're relaxed. Maintain this state with regular breaks.",
    "Moderate": "Consider stress-relief techniques: deep breathing, meditation, or short walks.",
    "High": "High stress detected. Please take immediate steps to relax. Consult a professional if persistent."
}

# Session Config
SESSION_DURATION_MIN = 5  # minimum session length in seconds
SESSION_DURATION_MAX = 3600  # max session length in seconds

# Export formats
EXPORT_FORMATS = ["PDF", "CSV", "JSON"]
