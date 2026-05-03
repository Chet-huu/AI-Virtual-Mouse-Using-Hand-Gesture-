import cv2
import time
import pyautogui
from hand_tracker import HandTracker
from gesture_detector import GestureDetector
from mouse_controller import MouseController
from calibration import Calibrator

def run():
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
    ok, frame = cap.read()
    if not ok:
        return
    h, w = frame.shape[:2]
    screen_w, screen_h = pyautogui.size()
    tracker = HandTracker(max_hands=1)
    detector = GestureDetector()
    mouse = MouseController(smooth_alpha=0.30, screen_size=(screen_w, screen_h), deadzone_px=6, max_step_px=30, buffer_len=5)
    calibrator = Calibrator(frame_size=(w, h), screen_size=(screen_w, screen_h))
    ui_text = ""
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        infos = tracker.process(frame)
        actions = detector.detect(infos)
        if infos:
            index_tip = infos[0]["landmarks"][8]
            sx, sy = calibrator.map_point(index_tip, None)
            mouse.move_to(sx, sy)
        for act in actions:
            if act["type"] == "LEFT_CLICK":
                mouse.left_click()
                ui_text = "Left Click"
            elif act["type"] == "RIGHT_CLICK":
                mouse.right_click()
                ui_text = "Right Click"
            elif act["type"] == "SCROLL":
                mouse.scroll(act["amount"])
                ui_text = "Scroll" 
            elif act["type"] == "DRAG_START":
                mouse.drag_start()
                ui_text = "Drag"
            elif act["type"] == "DRAG_END":
                mouse.drag_end()
                ui_text = ""
            elif act["type"] == "MOVE":
                pass
        overlay = frame.copy()
        if infos:
            x_min, y_min, x_max, y_max = infos[0]["bbox"]
            cv2.rectangle(overlay, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)
            cv2.circle(overlay, infos[0]["landmarks"][8], 6, (255, 0, 0), -1)
        if ui_text:
            cv2.putText(overlay, ui_text, (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 255, 255), 2)
        status = f"alpha={mouse.smooth_alpha:.2f} dz={mouse.deadzone_px} step={mouse.max_step_px} scrollInv={mouse.scroll_invert}"
        cv2.putText(overlay, status, (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.imshow("AI Virtual Mouse", overlay)
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        if key == ord(']'):
            mouse.smooth_alpha = min(0.8, mouse.smooth_alpha + 0.05)
        if key == ord('['):
            mouse.smooth_alpha = max(0.05, mouse.smooth_alpha - 0.05)
        if key == ord('='):
            mouse.max_step_px = min(80, mouse.max_step_px + 5)
        if key == ord('-'):
            mouse.max_step_px = max(10, mouse.max_step_px - 5)
        if key == ord(';'):
            mouse.deadzone_px = min(20, mouse.deadzone_px + 1)
        if key == ord("'"):
            mouse.deadzone_px = max(0, mouse.deadzone_px - 1)
        if key == ord('i'):
            mouse.scroll_invert *= -1
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run()
 
