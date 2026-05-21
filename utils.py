import os
import cv2
import numpy as np

def ensure_dirs(base='.'):
    os.makedirs(os.path.join(base, 'assets'), exist_ok=True)
    os.makedirs(os.path.join(base, 'reports'), exist_ok=True)
    os.makedirs(os.path.join(base, 'models'), exist_ok=True)

def draw_landmarks(frame, landmarks, color=(0,255,0)):
    h, w = frame.shape[:2]
    for lm in landmarks:
        x, y = int(lm[0]*w), int(lm[1]*h)
        cv2.circle(frame, (x,y), 1, color, -1)

def extract_forehead_roi(frame, landmarks, margin=0.15):
    # landmarks is list of (x,y) normalized
    h, w = frame.shape[:2]
    # take upper forehead between eyebrows approximate
    # use landmark 10 (forehead top) if available otherwise compute
    xs = [p[0] for p in landmarks]
    ys = [p[1] for p in landmarks]
    minx, maxx = min(xs), max(xs)
    miny, maxy = min(ys), max(ys)
    y1 = max(0, miny - margin*(maxy-miny))
    y2 = min(1, miny + (maxy-miny)*0.1)
    x1 = max(0, minx + (maxx-minx)*0.15)
    x2 = min(1, maxx - (maxx-minx)*0.15)
    x1i, x2i = int(x1*w), int(x2*w)
    y1i, y2i = int(y1*h), int(y2*h)
    if x2i - x1i <=0 or y2i - y1i <=0:
        return None
    roi = frame[y1i:y2i, x1i:x2i]
    return roi
