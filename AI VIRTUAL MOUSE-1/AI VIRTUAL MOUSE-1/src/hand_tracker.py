import cv2
import numpy as np
from mediapipe.python.solutions import hands as mp_hands
from mediapipe.python.solutions import drawing_utils as mp_drawing
from mediapipe.python.solutions import drawing_styles as mp_styles

class HandTracker:
    def __init__(self, max_hands=1, detection_confidence=0.8, tracking_confidence=0.7):
        self.max_hands = max_hands
        self.hands = mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=max_hands,
            min_detection_confidence=detection_confidence,
            min_tracking_confidence=tracking_confidence,
        )
        self.drawer = mp_drawing
        self.styles = mp_styles

    def process(self, frame_bgr):
        h, w = frame_bgr.shape[:2]
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self.hands.process(frame_rgb)
        hands_info = []
        if result.multi_hand_landmarks and result.multi_handedness:
            for hand_landmarks, handedness in zip(result.multi_hand_landmarks, result.multi_handedness):
                pts = []
                for lm in hand_landmarks.landmark:
                    x = int(lm.x * w)
                    y = int(lm.y * h)
                    pts.append((x, y))
                bbox_x = [p[0] for p in pts]
                bbox_y = [p[1] for p in pts]
                x_min = max(0, min(bbox_x))
                y_min = max(0, min(bbox_y))
                x_max = min(w - 1, max(bbox_x))
                y_max = min(h - 1, max(bbox_y))
                fingers_up = self._fingers_up(pts, handedness.classification[0].label)
                hands_info.append({
                    "landmarks": pts,
                    "bbox": (x_min, y_min, x_max, y_max),
                    "handedness": handedness.classification[0].label,
                    "fingers_up": fingers_up,
                })
        return hands_info

    def draw(self, frame_bgr, hand_info_list):
        if not hand_info_list:
            return frame_bgr
        h, w = frame_bgr.shape[:2]
        frame_rgb = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)
        result = self.hands.process(frame_rgb)
        if result.multi_hand_landmarks:
            for hand_landmarks in result.multi_hand_landmarks:
                self.drawer.draw_landmarks(
                    frame_bgr,
                    hand_landmarks,
                    mp_hands.HAND_CONNECTIONS,
                    self.styles.get_default_hand_landmarks_style(),
                    self.styles.get_default_hand_connections_style(),
                )
        for info in hand_info_list:
            x_min, y_min, x_max, y_max = info["bbox"]
            cv2.rectangle(frame_bgr, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
        return frame_bgr

    def _fingers_up(self, pts, handed_label):
        tips = [4, 8, 12, 16, 20]
        pips = [2, 6, 10, 14, 18]
        states = [False] * 5
        thumb_tip = pts[tips[0]][0]
        thumb_ip = pts[pips[0]][0]
        if handed_label == "Right":
            states[0] = thumb_tip > thumb_ip
        else:
            states[0] = thumb_tip < thumb_ip
        for i in range(1, 5):
            states[i] = pts[tips[i]][1] < pts[pips[i]][1]
        return states
