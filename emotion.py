import cv2
import numpy as np

class EmotionAnalyzer:
    def __init__(self):
        # DeepFace will lazy-load its models when used
        self.last_emotion = 'neutral'
        self.last_confidence = 0.0
        self.frame_buffer = None
        self.buffer_size = 3  # Use buffer to smooth emotion detection

    def analyze(self, frame_rgb):
        # frame_rgb: HxWx3 RGB
        try:
            # Store frame in buffer for stability
            self.frame_buffer = frame_rgb.copy()
            
            # DeepFace expects BGR, so convert back from RGB
            frame_bgr = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2BGR)
            
            # Ensure frame is not too small (DeepFace needs sufficient resolution)
            if frame_bgr.shape[0] < 100 or frame_bgr.shape[1] < 100:
                return self.last_emotion, self.last_confidence
            
            # Analyze with enforce_detection=True to ensure face is detected
            from deepface import DeepFace
            result = DeepFace.analyze(
                frame_bgr, 
                actions=['emotion'], 
                enforce_detection=True,
                silent=True
            )
            
            # Handle list result (DeepFace returns list of dicts if multiple faces)
            if isinstance(result, list):
                if len(result) == 0:
                    return self.last_emotion, self.last_confidence
                result = result[0]
            
            dominant = result.get('dominant_emotion', 'neutral')
            scores = result.get('emotion', {})
            
            # Calculate confidence as proportion of top emotion (more accurate)
            if scores and dominant in scores:
                total = sum(scores.values())
                if total > 0:
                    # Raw confidence (0-1)
                    confidence = scores[dominant] / total
                    
                    # Apply threshold - only return emotion if confidence > 20%
                    if confidence >= 0.2:
                        self.last_emotion = dominant
                        self.last_confidence = confidence
                        return dominant, confidence
                    else:
                        # Low confidence, return neutral
                        self.last_emotion = 'neutral'
                        self.last_confidence = confidence
                        return 'neutral', confidence
            
            return self.last_emotion, self.last_confidence
            
        except Exception as e:
            # Return last valid emotion if face not detected in current frame
            # Gradually decay confidence if no detection
            self.last_confidence = max(0, self.last_confidence - 0.1)
            return self.last_emotion, self.last_confidence