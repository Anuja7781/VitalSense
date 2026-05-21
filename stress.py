from collections import deque

class StressEvaluator:
    def __init__(self):
        self.stress_history = deque(maxlen=30)  # Smooth stress over 30 frames
        self.last_stress_score = 0.0

    def evaluate(self, bpm, blink_rate, emotion):
        # Normalize inputs with better bounds
        hr_score = 0.0
        if bpm and bpm > 0:
            # Normal resting HR: 60-100 bpm
            # High HR: 100+ bpm
            if bpm < 60:
                hr_score = 0.0  # Low - relaxed
            elif bpm < 80:
                hr_score = (bpm - 60) / 20.0 * 0.3  # 0-0.3 for normal range
            elif bpm < 100:
                hr_score = 0.3 + (bpm - 80) / 20.0 * 0.2  # 0.3-0.5
            else:
                hr_score = min(1.0, 0.5 + (bpm - 100) / 40.0)  # 0.5-1.0 for elevated

        # Blink rate: normal is 12-20 blinks/min
        # High blink rate (>25) or very low (<8) indicates stress/fatigue
        blink_score = 0.0
        if blink_rate and blink_rate > 0:
            if blink_rate < 8:
                blink_score = 0.3  # Low blink = fatigue/drowsiness
            elif blink_rate < 12:
                blink_score = 0.2
            elif blink_rate < 20:
                blink_score = 0.1  # Normal - neutral
            elif blink_rate < 30:
                blink_score = 0.2 + (blink_rate - 20) / 10.0 * 0.3
            else:
                blink_score = min(1.0, 0.5 + (blink_rate - 30) / 30.0)  # Very high blink = high stress

        # Emotion score: negative emotions = high stress
        # Different emotions have different stress implications
        emotion_lower = emotion.lower() if emotion else 'neutral'
        emo_score = 0.0
        
        if emotion_lower in ['angry']:
            emo_score = 0.9  # Very high stress
        elif emotion_lower in ['sad', 'fear']:
            emo_score = 0.7  # High stress
        elif emotion_lower in ['surprised']:
            emo_score = 0.4  # Moderate stress
        elif emotion_lower in ['disgust']:
            emo_score = 0.6
        elif emotion_lower in ['happy', 'neutral']:
            emo_score = 0.0  # Low stress
        else:
            emo_score = 0.2  # Unknown - slightly elevated

        # Weighted fusion - emphasize HR (most reliable) and emotion
        stress_score = 0.45 * hr_score + 0.35 * emo_score + 0.2 * blink_score
        
        # Smooth over history for stability
        self.stress_history.append(stress_score)
        if len(self.stress_history) > 0:
            smoothed_score = sum(self.stress_history) / len(self.stress_history)
        else:
            smoothed_score = stress_score
        
        self.last_stress_score = smoothed_score

        # Map to categories with hysteresis to prevent flickering
        if smoothed_score > 0.68:
            level = 'High'
        elif smoothed_score > 0.38:
            level = 'Moderate'
        else:
            level = 'Low'
        
        return level, float(smoothed_score)
