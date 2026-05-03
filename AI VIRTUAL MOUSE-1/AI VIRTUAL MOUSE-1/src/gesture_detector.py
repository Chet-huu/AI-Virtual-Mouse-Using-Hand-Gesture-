import math
import time

class GestureDetector:
    def __init__(self):
        self.left_click_latch = False
        self.right_click_latch = False
        self.dragging = False
        self.scroll_anchor_y = None
        self.scroll_active = False
        self._last_left_ts = 0.0
        self._last_right_ts = 0.0
        self._click_cooldown = 0.20
        self._drag_arm_ts = None
        self._drag_hold_ms = 250

    def detect(self, hand_info):
        actions = []
        if not hand_info:
            if self.dragging:
                actions.append({"type": "DRAG_END"})
                self.dragging = False
            self.left_click_latch = False
            self.right_click_latch = False
            self.scroll_active = False
            self.scroll_anchor_y = None
            self._drag_arm_ts = None
            return actions
        info = hand_info[0]
        pts = info["landmarks"]
        fingers = info["fingers_up"]
        x_min, y_min, x_max, y_max = info["bbox"]
        bw = max(1, x_max - x_min)
        bh = max(1, y_max - y_min)
        scale = math.hypot(bw, bh)
        index_tip = pts[8]
        thumb_tip = pts[4]
        middle_tip = pts[12]
        pinch_ti = self._dist(index_tip, thumb_tip)
        pinch_im = self._dist(index_tip, middle_tip)
        ti_press = 0.18 * scale
        ti_release = 0.24 * scale
        im_press = 0.17 * scale
        im_release = 0.22 * scale
        drag_press = 0.16 * scale
        drag_release = 0.20 * scale
        now = time.monotonic()
        if pinch_ti < ti_press and sum(fingers) >= 1 and not self.dragging:
            if self._drag_arm_ts is None:
                self._drag_arm_ts = now
            if not self.left_click_latch and (now - self._last_left_ts) > self._click_cooldown and (now - self._drag_arm_ts) < (self._drag_hold_ms / 1000.0):
                actions.append({"type": "LEFT_CLICK"})
                self.left_click_latch = True
                self._last_left_ts = now
        elif pinch_ti > ti_release or sum(fingers) == 0:
            self.left_click_latch = False
            self._drag_arm_ts = None
        if pinch_im < im_press and sum(fingers) >= 2:
            if not self.right_click_latch and (now - self._last_right_ts) > self._click_cooldown:
                actions.append({"type": "RIGHT_CLICK"})
                self.right_click_latch = True
                self._last_right_ts = now
        elif pinch_im > im_release or sum(fingers) < 2:
            self.right_click_latch = False
        if fingers[1] and fingers[2] and not fingers[0] and not fingers[3] and not fingers[4]:
            if not self.scroll_active:
                self.scroll_anchor_y = (index_tip[1] + middle_tip[1]) / 2.0
                self.scroll_active = True
            avg_y = (index_tip[1] + middle_tip[1]) / 2.0
            delta = avg_y - self.scroll_anchor_y
            thr = max(5, int(0.035 * scale))
            if abs(delta) > thr:
                amt = int(delta / thr)
                if amt > 5:
                    amt = 5
                if amt < -5:
                    amt = -5
                if amt != 0:
                    actions.append({"type": "SCROLL", "amount": amt})
                self.scroll_anchor_y = avg_y
        else:
            self.scroll_active = False
            self.scroll_anchor_y = None
        if pinch_ti < drag_press:
            if self._drag_arm_ts is None:
                self._drag_arm_ts = now
            if not self.dragging and (now - self._drag_arm_ts) >= (self._drag_hold_ms / 1000.0):
                actions.append({"type": "DRAG_START"})
                self.dragging = True
        elif pinch_ti > drag_release:
            if self.dragging:
                actions.append({"type": "DRAG_END"})
                self.dragging = False
            self._drag_arm_ts = None
        actions.append({"type": "MOVE", "point": index_tip})
        return actions

    def _dist(self, a, b):
        return math.hypot(a[0] - b[0], a[1] - b[1])
