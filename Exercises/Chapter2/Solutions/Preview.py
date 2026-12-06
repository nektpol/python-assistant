"""HighGUI event handling for the reference preview applications."""

import cv2
import numpy as np


QUIT_KEYS = (ord("q"), ord("Q"), 27)  # 27 is Escape.


def preview_key(window: str) -> int:
    # waitKey both reads input and lets HighGUI process repaint and close
    # events. The delay is a wait request and provides no FPS guarantee.
    key = cv2.waitKey(1) & 0xFF
    if key in QUIT_KEYS:
        return key

    # Treat a closed window like Escape. On a GUI backend that cannot query
    # the visibility property, the keyboard exit remains available.
    if cv2.currentUIFramework() == "WAYLAND":
        return key
    try:
        visible = cv2.getWindowProperty(window, cv2.WND_PROP_VISIBLE)
    except cv2.error:
        return 27
    return 27 if visible < 1 else key


def draw_lines(image: np.ndarray, lines: list[str]) -> None:
    # Draw a dark outline and then the colored text at the same position.
    # This keeps a diagnostic readable over both bright and dark frames.
    for row, text in enumerate(lines, start=1):
        origin = (12, 24 * row)
        cv2.putText(image, text, origin, cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(image, text, origin, cv2.FONT_HERSHEY_SIMPLEX, .55, (100, 240, 150), 1, cv2.LINE_AA)
