# AI Virtual Mouse Using Hand Gestures

## Overview

This Python application controls the mouse using hand gestures captured from a webcam. It tracks the hand in real time, maps the index fingertip to the cursor, and recognizes simple gestures for left/right click, scroll, and drag.

## Features

- Real‑time hand tracking with MediaPipe Hands
- Cursor movement via index fingertip with smoothing
- Gestures: thumb‑index pinch for left click, index‑middle pinch for right click
- Two‑finger scroll (index+middle) by vertical motion
- Pinch with fist to drag (hold) and release to drop
- Minimal on‑screen overlay for status and landmarks

## Requirements

- Python 3.9–3.12
- Webcam
- Windows/macOS/Linux (tested primarily on Windows)

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS/Linux activate:

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python src/main.py
```

## Gesture Guide

- Left Click: Thumb and index pinch
- Right Click: Index and middle pinch
- Scroll: Index and middle up, move hand up/down
- Drag: Maintain thumb‑index pinch with fist; release to drop

## Tips

- Ensure good lighting and a clear background
- Keep the hand within the bounding box shown on screen
- Press `q` to quit

## Structure

- `src/hand_tracker.py`: MediaPipe tracking and basic finger state
- `src/gesture_detector.py`: Gesture interpretation to mouse actions
- `src/mouse_controller.py`: Mouse movement, clicks, scroll, drag
- `src/calibration.py`: Map camera coordinates to screen space
- `src/main.py`: Application loop and UI overlay

## Notes

- If scrolling direction feels inverted, adjust the sign in `MouseController.scroll`.
- If clicks happen too frequently, tune pinch thresholds in `GestureDetector`.
