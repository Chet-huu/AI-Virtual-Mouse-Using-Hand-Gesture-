import numpy as np

class Calibrator:
    def __init__(self, frame_size, screen_size, margin_ratio=0.05):
        self.frame_w, self.frame_h = frame_size
        self.screen_w, self.screen_h = screen_size
        self.margin_ratio = margin_ratio

    def map_point(self, pt, bbox=None):
        x, y = pt
        if bbox is None:
            roi_w = int(self.frame_w * (1 - 2 * self.margin_ratio))
            roi_h = int(self.frame_h * (1 - 2 * self.margin_ratio))
            x_min = int(self.frame_w * self.margin_ratio)
            y_min = int(self.frame_h * self.margin_ratio)
            x_max = x_min + roi_w
            y_max = y_min + roi_h
        else:
            x_min, y_min, x_max, y_max = bbox
            roi_w = max(1, x_max - x_min)
            roi_h = max(1, y_max - y_min)
        nx = (x - x_min) / roi_w
        ny = (y - y_min) / roi_h
        nx = max(0.0, min(1.0, nx))
        ny = max(0.0, min(1.0, ny))
        sx = nx * self.screen_w
        sy = ny * self.screen_h
        return int(sx), int(sy)
