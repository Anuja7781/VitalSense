import numpy as np
from collections import deque
from scipy.signal import butter, filtfilt
from datetime import datetime

class HeartRateEstimator:
    def __init__(self, buffer_len=300, fps=30):
        self.buffer_len = buffer_len
        self.green_buffer = deque(maxlen=buffer_len)
        self.time_buffer = deque(maxlen=buffer_len)
        self.fps = fps
        self.history = deque(maxlen=200)  # Keep last 200 valid BPM readings
        self.last_valid_bpm = 60.0  # Default fallback

    def bandpass(self, signal, fs, low=0.7, high=3.5, order=4):
        """Apply bandpass filter to extract HR signal"""
        try:
            nyq = 0.5 * fs
            lown, highn = low / nyq, high / nyq
            # Clamp to valid range
            lown = max(0.001, min(0.999, lown))
            highn = max(0.001, min(0.999, highn))
            if lown >= highn:
                highn = min(0.999, lown + 0.1)
            b, a = butter(order, [lown, highn], btype='band')
            return filtfilt(b, a, signal)
        except Exception:
            return signal

    def extract_forehead_roi_mean(self, frame_rgb, landmarks):
        """Extract mean green channel value from forehead region"""
        if landmarks is None or len(landmarks) < 10:
            return None
        
        h, w = frame_rgb.shape[:2]
        
        # Use landmarks to find forehead region
        # Landmarks 10 (forehead top) and approximate area between eyebrows
        xs = [p[0] for p in landmarks[:100]]  # Use first 100 landmarks (face region)
        ys = [p[1] for p in landmarks[:100]]
        
        if not xs or not ys:
            return None
            
        minx, maxx = min(xs), max(xs)
        miny, maxy = min(ys), max(ys)
        
        # Forehead is top 15-30% of face, centered horizontally
        margin_h = (maxy - miny) * 0.15
        x1 = int((minx + 0.15 * (maxx - minx)) * w)
        x2 = int((maxx - 0.15 * (maxx - minx)) * w)
        y1 = int((miny - margin_h * 0.5) * h)
        y2 = int((miny + margin_h * 0.3) * h)
        
        # Ensure bounds
        x1 = max(0, min(x1, w - 1))
        x2 = max(x1 + 1, min(x2, w - 1))
        y1 = max(0, min(y1, h - 1))
        y2 = max(y1 + 1, min(y2, h - 1))
        
        roi = frame_rgb[y1:y2, x1:x2]
        
        if roi.size == 0:
            return None
        
        # Extract green channel and compute mean
        green_mean = np.mean(roi[:, :, 1])
        return float(green_mean)

    def update(self, frame_rgb, landmarks):
        """Update BPM estimation from frame"""
        green_val = self.extract_forehead_roi_mean(frame_rgb, landmarks)
        
        if green_val is None:
            return self.last_valid_bpm
        
        self.green_buffer.append(green_val)
        self.time_buffer.append(datetime.now().timestamp())
        
        # Need minimum signal length for FFT
        if len(self.green_buffer) < 100:
            return self.last_valid_bpm
        
        # Prepare signal
        sig = np.array(self.green_buffer, dtype=np.float64)
        times = np.array(self.time_buffer, dtype=np.float64)
        
        # Detrend and normalize
        sig = sig - np.mean(sig)
        sig_std = np.std(sig)
        if sig_std > 0:
            sig = sig / sig_std
        
        # Estimate sampling frequency
        fs = float(len(times)) / max(1.0, (times[-1] - times[0]))
        
        # Apply bandpass filter (0.75-3.5 Hz = 45-210 bpm)
        try:
            filt = self.bandpass(sig, fs, low=0.75, high=3.5)
        except Exception:
            return self.last_valid_bpm
        
        # FFT for frequency detection
        n = len(filt)
        freqs = np.fft.rfftfreq(n, d=1.0 / fs)
        fft = np.abs(np.fft.rfft(filt))
        
        # Find peak in HR range (0.75-3.5 Hz)
        idx = np.where((freqs >= 0.75) & (freqs <= 3.5))[0]
        
        if len(idx) == 0:
            return self.last_valid_bpm
        
        peak_idx = idx[np.argmax(fft[idx])]
        peak_freq = freqs[peak_idx]
        bpm = peak_freq * 60.0
        
        # Outlier detection: reject if BPM is unrealistic (>50 bpm jump)
        if len(self.history) > 0:
            last_bpm = self.history[-1][1]
            if abs(bpm - last_bpm) > 50:
                # Reject outlier, return smoothed value
                avg_bpm = np.mean([b for _, b in list(self.history)[-5:]])
                return avg_bpm
        
        # Sanity check: BPM should be 40-180
        if bpm < 40 or bpm > 180:
            return self.last_valid_bpm
        
        # Store in history
        self.history.append((datetime.now(), bpm))
        self.last_valid_bpm = bpm
        
        return float(bpm)

    def get_history(self):
        """Return time-series for plotting"""
        times = [t.strftime('%H:%M:%S') for t, b in self.history]
        beats = [b for t, b in self.history]
        return times, beats
