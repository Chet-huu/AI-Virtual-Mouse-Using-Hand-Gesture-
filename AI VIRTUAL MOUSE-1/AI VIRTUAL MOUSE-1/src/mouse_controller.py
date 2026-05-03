import time
import pyautogui

class MouseController:
    def __init__(self, smooth_alpha=0.25, screen_size=None, deadzone_px=4, max_step_px=35, buffer_len=3):
        pyautogui.FAILSAFE = False
        self.screen_w, self.screen_h = screen_size or pyautogui.size()
        self.smooth_alpha = smooth_alpha
        self.deadzone_px = deadzone_px
        self.max_step_px = max_step_px
        self.buffer_len = buffer_len
        self.last_x = None
        self.last_y = None
        self.dragging = False
        self.scroll_invert = 1
        self._buf = []

    def move_to(self, x, y):
        tx = max(0, min(self.screen_w - 1, int(x)))
        ty = max(0, min(self.screen_h - 1, int(y)))
        self._buf.append((tx, ty))
        if len(self._buf) > self.buffer_len:
            self._buf.pop(0)
        mx = int(sum(p[0] for p in self._buf) / len(self._buf))
        my = int(sum(p[1] for p in self._buf) / len(self._buf))
        if self.last_x is None:
            self.last_x, self.last_y = mx, my
        dx = mx - self.last_x
        dy = my - self.last_y
        if abs(dx) < self.deadzone_px:
            dx = 0
        if abs(dy) < self.deadzone_px:
            dy = 0
        if dx > self.max_step_px:
            dx = self.max_step_px
        if dx < -self.max_step_px:
            dx = -self.max_step_px
        if dy > self.max_step_px:
            dy = self.max_step_px
        if dy < -self.max_step_px:
            dy = -self.max_step_px
        spd = abs(dx) + abs(dy)
        eff_alpha = self.smooth_alpha + (spd / 200.0)
        if eff_alpha > 0.8:
            eff_alpha = 0.8
        if eff_alpha < 0.05:
            eff_alpha = 0.05
        sx = int(self.last_x + eff_alpha * dx)
        sy = int(self.last_y + eff_alpha * dy)
        self.last_x, self.last_y = sx, sy
        pyautogui.moveTo(sx, sy)

    def left_click(self):
        pyautogui.click(button="left")

    def right_click(self):
        pyautogui.click(button="right")

    def scroll(self, amount):
        pyautogui.scroll(-int(amount) * self.scroll_invert)

    def drag_start(self):
        if not self.dragging:
            pyautogui.mouseDown()
            self.dragging = True

    def drag_end(self):
        if self.dragging:
            pyautogui.mouseUp()
            self.dragging = False
