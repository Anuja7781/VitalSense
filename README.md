# VitalSense v2.0 - AI-Powered Contactless Health Monitoring System

> **Award-Winning Final Year Computer Engineering Project**
> 
> Advanced AI-based real-time health monitoring system using contactless computer vision

## 🎯 Project Overview

VitalSense is a **professional-grade AI healthcare application** that uses your webcam to perform real-time, contactless health analysis. It combines cutting-edge computer vision, signal processing, and machine learning to monitor:

- ❤️ **Heart Rate** (rPPG-based estimation with FFT)
- 😊 **Emotion Recognition** (DeepFace deep learning)
- 😴 **Fatigue/Drowsiness Detection** (Eye aspect ratio & blink analysis)
- 😰 **Stress Level** (Weighted fusion of HR, blink rate, emotions)
- ✨ **Wellness Score** (Comprehensive 0-100 metric)
- 📊 **Advanced Analytics** (HRV, trends, health insights)

## ✨ Key Features

### 🔴 Real-Time Monitoring
- Live webcam feed with face landmark visualization
- 30 FPS processing with minimal latency
- Smooth, responsive UI updates

### 🧠 Advanced AI Algorithms
- **DeepFace** for emotion detection (happy, sad, angry, fear, neutral, surprised)
- **MediaPipe Face Mesh** for facial landmark detection (fallback to OpenCV)
- **rPPG (remote Photoplethysmography)** for non-contact heart rate estimation
- **Signal Processing** with bandpass filtering and FFT for BPM extraction
- **HRV (Heart Rate Variability)** calculation using RMSSD metric
- **Intelligent Alerts** with severity levels and deduplication

### 📱 Multi-Page Dashboard
- **🏥 Monitor Page** – Live real-time monitoring with session control
- **📈 Dashboard** – Historical data, trends, session analytics
- **🧠 Insights Page** – AI-generated health insights and analysis
- **📄 Reports Page** – PDF, CSV, JSON export options
- **⚙️ Settings Page** – User configuration and thresholds

### 💾 Data Persistence
- **SQLite Database** with 3 tables (sessions, metrics, alerts)
- Session logging and history tracking
- User stats aggregation over time
- Complete audit trail of all health events

### 📊 Advanced Analytics
- Heart rate trends and patterns
- Stress level evolution
- Fatigue progression analysis
- Emotion distribution pie charts
- Wellness score breakdown by components
- 30+ intelligent health insights

### 📄 Report Generation
- **PDF Reports** with formatted health data and recommendations
- **CSV Export** for spreadsheet analysis
- **JSON Export** for programmatic access
- Timestamped, downloadable files

### 🎨 Professional UI/UX
- Dark theme with healthcare aesthetic
- Gradient-styled metric cards
- Interactive Plotly charts
- Real-time gauge widgets
- Color-coded alerts (info, warning, critical)
- Fully responsive layout

## 📁 Project Structure

```
VitalSense/
├── app.py                      # 🚀 Main multi-page Streamlit app
├── config.py                   # ⚙️ Configuration & constants
├── database.py                 # 💾 SQLite session management
├── analytics.py                # 📊 Advanced health analytics & HRV
├── notifications.py            # 🔔 Alert system with severity levels
├── ui_components.py            # 🎨 Reusable Streamlit UI components
├── emotion.py                  # 😊 DeepFace emotion detection
├── fatigue.py                  # 😴 Eye aspect ratio & blink detection
├── heart_rate.py               # ❤️ rPPG-based BPM estimation
├── stress.py                   # 😰 Weighted stress evaluation
├── report_advanced.py          # 📄 Multi-format report generation
├── report.py                   # 📋 Basic PDF report (legacy)
├── utils.py                    # 🛠️ Helper functions
├── requirements.txt            # 📦 Python dependencies
├── README.md                   # 📖 This file
│
├── data/                       # 📊 SQLite database & exports
│   └── vitalsense.db
├── reports/                    # 📄 Generated reports
├── models/                     # 🧠 AI model storage
├── logs/                       # 📝 Application logs
└── assets/                     # 🎨 Static assets

```

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10 or 3.11 (recommended)
- Webcam/camera
- Windows/macOS/Linux

### Step 1: Create Virtual Environment
```bash
python -m venv venv

# On Windows
.\venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### Step 2: Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 3: Run the Application
```bash
python -m streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📖 Usage Guide

### Starting a Session
1. Go to **🏥 Monitor** tab
2. Click **▶️ Start Session**
3. Position your face clearly in front of the webcam
4. Ensure good lighting

### Live Monitoring
- **Heart Rate**: Watch real-time BPM with live chart
- **Emotion**: See detected emotion with confidence %
- **Fatigue**: Monitor fatigue level (0-100%)
- **Stress**: View stress category (Low/Moderate/High)
- **Wellness**: Overall wellness score (0-100)

### View Analytics
- Go to **📈 Dashboard** for session history
- Go to **🧠 Insights** for AI-generated health insights
- View emotion distribution, HRV, and wellness breakdown

### Generate Reports
- Click **📕 Generate PDF** for formatted health report
- Click **📊 Export CSV** for spreadsheet analysis
- Click **📦 Export JSON** for programmatic access

### Configure Settings
- **⚙️ Settings** tab for user profile and thresholds
- Enable/disable alerts
- View system information

## 📊 Technical Architecture

### Signal Processing Pipeline
```
Raw Webcam Frame (RGB)
    ↓
Face Detection (MediaPipe / OpenCV)
    ↓
ROI Extraction (Forehead region)
    ↓
Green Channel Isolation
    ↓
Detrending & Normalization
    ↓
Bandpass Filter (0.75-3.5 Hz)
    ↓
FFT Analysis
    ↓
Peak Frequency → BPM (×60)
    ↓
Outlier Detection & Smoothing
```

### Emotion Detection
- **Model**: DeepFace with pre-trained weights
- **Emotions**: happy, sad, angry, fear, neutral, surprised, disgust
- **Input**: BGR frame (converted from RGB)
- **Output**: Dominant emotion + confidence score

### Fatigue Detection
- **Method**: Eye Aspect Ratio (EAR) + blink counting
- **EAR Threshold**: 0.22 (blink), 0.18 (drowsiness)
- **Blink Rate**: Normal 12-20/min, High >25/min
- **Output**: Fatigue level (0-1)

### Stress Evaluation
- **HR Component**: 50% weight
- **Emotion Component**: 30% weight (negative emotions = high stress)
- **Blink Rate Component**: 20% weight
- **Smoothing**: 30-frame moving average for stability

## 🔧 Configuration

Edit `config.py` to customize:
- HR thresholds
- Blink rate ranges
- Fatigue/stress thresholds
- Color scheme
- Directory paths
- Alert messages

Example:
```python
HR_HIGH_THRESHOLD = 110  # BPM
HR_CRITICAL_THRESHOLD = 140  # BPM
FATIGUE_THRESHOLD_WARNING = 0.6  # 60%
STRESS_HIGH_THRESHOLD = 0.65
```

## 📦 Dependencies

Key libraries:
- **Streamlit** - Web UI framework
- **OpenCV** - Computer vision
- **MediaPipe** - Face mesh detection
- **DeepFace** - Emotion recognition
- **NumPy/SciPy** - Signal processing
- **Plotly** - Interactive charts
- **FPDF** - PDF report generation
- **SQLite3** - Database (built-in)

Full list in `requirements.txt`

## ⚠️ Important Notes

- **Not a Medical Device**: This app is for wellness tracking only, not medical diagnosis
- **Privacy**: No data is uploaded to cloud; everything runs locally
- **Lighting**: Perform best in well-lit environments
- **Distance**: Position face 20-60cm from webcam
- **Stability**: Hold steady for accurate readings

## 📈 Performance Tips

- Close other camera apps before running
- Ensure good lighting (avoid backlighting)
- Keep your face in the center of frame
- Stable facial expression for better emotion detection
- 30+ seconds for accurate heart rate estimation

## 🐛 Troubleshooting

### Webcam Error
```
❌ Unable to access webcam
```
**Fix**: Close other camera apps, restart the app

### Low Emotion Confidence
- Improve lighting
- Make clearer facial expressions
- Move closer to camera

### Unstable BPM Values
- Ensure face is well-lit
- Minimize motion artifacts
- Wait 30+ seconds for signal stabilization

### Mediapipe Error
- Reinstall mediapipe: `pip install --upgrade mediapipe`
- App automatically falls back to OpenCV

## 📊 Database Schema

### sessions table
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY,
    session_id TEXT UNIQUE,
    user_name TEXT,
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    duration_seconds INTEGER,
    avg_heart_rate REAL,
    avg_stress_level TEXT,
    avg_fatigue REAL,
    avg_emotion TEXT,
    wellness_score REAL
)
```

### metrics table
```sql
CREATE TABLE metrics (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    timestamp TIMESTAMP,
    heart_rate REAL,
    emotion TEXT,
    emotion_confidence REAL,
    fatigue_level REAL,
    stress_level TEXT,
    stress_score REAL,
    wellness_score REAL
)
```

### alerts table
```sql
CREATE TABLE alerts (
    id INTEGER PRIMARY KEY,
    session_id TEXT,
    timestamp TIMESTAMP,
    alert_type TEXT,
    message TEXT,
    severity TEXT
)
```

## 🎓 For Academic Use

This project demonstrates:
- **Computer Vision**: Face detection, landmark extraction
- **Signal Processing**: Bandpass filtering, FFT analysis
- **Machine Learning**: Deep learning model integration
- **Software Engineering**: Modular architecture, database design
- **Data Visualization**: Real-time charting, dashboards
- **Software Architecture**: Multi-page apps, separation of concerns

### Paper & Presentation Points
- Remote photoplethysmography (rPPG) for contactless HR
- Heart Rate Variability (HRV) analysis for stress detection
- Real-time emotion recognition with CNNs
- Eye aspect ratio for fatigue monitoring
- SQLite database for health data persistence
- Streamlit for rapid prototyping of health apps

## 📝 License

This project is created for educational and portfolio purposes.

## 🤝 Contributing

Feel free to extend with:
- Sleep stage detection
- Breathing rate estimation
- Blood oxygen estimation
- Exercise intensity classification
- Advanced HRV analytics
- Mobile app version

## 👨‍💼 Author

Created as a Final Year Computer Engineering Project showcasing expertise in:
- AI/ML integration
- Real-time processing
- Full-stack development
- Healthcare tech
- Professional software architecture

---

**Made with ❤️ for healthcare innovation**

For questions or issues, check the Troubleshooting section or review the code comments.
