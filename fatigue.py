import mediapipe as mp
import numpy as np
import time
from collections import deque
import cv2

USE_MEDIAPIPE_SOLUTIONS = hasattr(mp, 'solutions')


class FatigueAnalyzer:
    # Landmarks indices for MediaPipe face mesh (if available)
    LEFT_EYE = [33, 160, 158, 133, 153, 144]
    RIGHT_EYE = [362, 385, 387, 263, 373, 380]

    def __init__(self):
        self.blinks = 0
        self.last_blink_time = 0
        self.blink_deque = deque(maxlen=60)
        self.blink_rate = 0.0

        if USE_MEDIAPIPE_SOLUTIONS:
            mp_face = mp.solutions.face_mesh
            self.face = mp_face.FaceMesh(static_image_mode=False, max_num_faces=1,
                                         refine_landmarks=True, min_detection_confidence=0.5)
            self.mode = 'mediapipe'
        else:
            # fallback to OpenCV Haar cascades for face/eye detection
            self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
            self.mode = 'opencv'

    def process_face(self, frame_rgb):
        # returns normalized landmark list or None
        if self.mode == 'mediapipe':
            results = self.face.process(frame_rgb)
            if not results or not results.multi_face_landmarks:
                return None
            lm = results.multi_face_landmarks[0].landmark
            pts = [(p.x, p.y) for p in lm]
            return pts

        # OpenCV fallback: return approximate eye landmarks (6 points per eye)
        gray = cv2.cvtColor(frame_rgb, cv2.COLOR_RGB2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.1, 4)
        if len(faces) == 0:
            return None
        x, y, w, h = faces[0]
        roi_gray = gray[y:y+h, x:x+w]
        eyes = self.eye_cascade.detectMultiScale(roi_gray)
        # find up to two eyes
        eye_boxes = eyes[:2]
        landmarks = []
        for (ex, ey, ew, eh) in eye_boxes:
            # approximate 6 landmarks: left, top-left, top-right, right, bottom-right, bottom-left
            lx = (x + ex) / frame_rgb.shape[1]
            rx = (x + ex + ew) / frame_rgb.shape[1]
            ty = (y + ey) / frame_rgb.shape[0]
            by = (y + ey + eh) / frame_rgb.shape[0]
            cx = (lx + rx) / 2
            cy = (ty + by) / 2
            landmarks.extend([(lx, cy), (lx, ty), (cx, ty), (rx, cy), (rx, by), (cx, by)])
        if len(landmarks) < 12:
            # pad with face corners normalized
            landmarks.extend([(x/frame_rgb.shape[1], y/frame_rgb.shape[0])] * (12 - len(landmarks)))
        return landmarks

    def _eye_aspect_ratio(self, eye_pts, img_shape=None):
        # eye_pts: list of 6 normalized landmark tuples
        import math

        def dist(a, b):
            return math.hypot(a[0] - b[0], a[1] - b[1])

        if len(eye_pts) < 6:
            return 0
        p1, p2, p3, p4, p5, p6 = eye_pts
        A = dist(p2, p6)
        B = dist(p3, p5)
        C = dist(p1, p4)
        if C == 0:
            return 0
        ear = (A + B) / (2.0 * C)
        return ear

    def update(self, landmarks):
        # returns fatigue_level (0-1), blinked(bool)
        if landmarks is None:
            return 0.0, False

        if self.mode == 'mediapipe':
            left = [landmarks[i] for i in self.LEFT_EYE]
            right = [landmarks[i] for i in self.RIGHT_EYE]
        else:
            # OpenCV fallback: landmarks hold two eyes each with 6 pts => total 12
            left = landmarks[0:6]
            right = landmarks[6:12]

        ear_l = self._eye_aspect_ratio(left)
        ear_r = self._eye_aspect_ratio(right)
        ear = (ear_l + ear_r) / 2.0

        # thresholds
        BLINK_EAR = 0.22
        DROWSY_EAR = 0.18
        blinked = False
        now = time.time()
        if ear < BLINK_EAR:
            # possible blink
            if now - self.last_blink_time > 0.2:
                self.blinks += 1
                self.blink_deque.append(now)
                self.last_blink_time = now
                blinked = True

        # compute blink rate per minute
        brate = 0
        if len(self.blink_deque) >= 2:
            span = max(1.0, self.blink_deque[-1] - self.blink_deque[0])
            brate = len(self.blink_deque) / span * 60.0

        # fatigue level heuristic
        fatigue = 0.0
        if ear < DROWSY_EAR:
            fatigue = 0.9
        elif ear < BLINK_EAR:
            fatigue = 0.5
        fatigue = min(1.0, fatigue + max(0, (brate - 20) / 60.0))

        self.blink_rate = brate
        return fatigue, blinked
