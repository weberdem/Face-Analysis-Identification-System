import cv2
import numpy as np
import os
import time

try:
    import mediapipe as mp
    from mediapipe.tasks import python
    from mediapipe.tasks.python import vision
    MODERN_LIBS_AVAILABLE = True
except ImportError:
    MODERN_LIBS_AVAILABLE = False

class FaceTracker:
    def __init__(self, detection_con=0.5, tracking_con=0.5):
        self.detection_con = detection_con
        self.tracking_con = tracking_con
        self.detector = None
        self.results = None
        
        model_path = 'face_landmarker.task'
        if MODERN_LIBS_AVAILABLE and os.path.exists(model_path):
            self._init_modern(model_path)
            print("INFO: MediaPipe Face Landmarker aktif.")
        else:
            print("Warning: 'face_landmarker.task' dosyasi eksik. Yuz takibi devre disi.")

    def _init_modern(self, model_path):
        base_options = python.BaseOptions(model_asset_path=model_path)
        options = vision.FaceLandmarkerOptions(
            base_options=base_options,
            min_face_detection_confidence=self.detection_con,
            min_face_presence_confidence=self.tracking_con,
            running_mode=vision.RunningMode.VIDEO
        )
        self.detector = vision.FaceLandmarker.create_from_options(options)

    def process(self, frame):
        if not self.detector: return None
        
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        timestamp_ms = int(time.time() * 1000)
        try:
            self.results = self.detector.detect_for_video(mp_image, timestamp_ms)
            return self.results
        except:
            return None

    def get_expression(self):
        """
        Analyze landmarks to detect expressions and states.
        """
        if not self.results or not self.results.face_landmarks:
            return "no_face"
        
        landmarks = self.results.face_landmarks[0]
        
        # Helper to get distance
        def dist(idx1, idx2):
            p1 = landmarks[idx1]
            p2 = landmarks[idx2]
            return ((p1.x - p2.x)**2 + (p1.y - p2.y)**2)**0.5

        # Mouth vertical / horizontal ratio
        mouth_h = dist(13, 14) 
        mouth_w = dist(61, 291)
        mouth_ratio = mouth_h / (mouth_w + 1e-6)

        # Eye Aspect Ratio (EAR)
        eye_r_h = dist(159, 145)
        eye_r_w = dist(33, 133)
        ear_r = eye_r_h / (eye_r_w + 1e-6)

        eye_l_h = dist(386, 374)
        eye_l_w = dist(362, 263)
        ear_l = eye_l_h / (eye_l_w + 1e-6)
        
        avg_ear = (ear_r + ear_l) / 2

        # Gaze / Attention
        # 4 is nose tip, 1 is forehead, 152 is chin
        # We can estimate head rotation crudely
        nose = landmarks[4]
        # If nose is too far from center of face width...
        face_left = landmarks[234]
        face_right = landmarks[454]
        face_center_x = (face_left.x + face_right.x) / 2
        nose_offset = abs(nose.x - face_center_x)

        if avg_ear < 0.15: return "sleeping"
        if nose_offset > 0.05: return "looking_away"
        if mouth_ratio > 0.4: return "surprise"
        if mouth_ratio > 0.15: return "smile"
        
        return "neutral"

    def get_status_message(self, expression):
        messages = {
            "sleeping": "Uyukluyor / Gozler kapali",
            "looking_away": "Baska yone bakiyor",
            "smile": "Gulumsedi",
            "surprise": "Sasirdi",
            "neutral": "Ekrana bakiyor",
            "no_face": "Yuz tespit edilemiyor"
        }
        return messages.get(expression, "Bilinmeyen durum")

    def close(self):
        if self.detector:
            self.detector.close()
