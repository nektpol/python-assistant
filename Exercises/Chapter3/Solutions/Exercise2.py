"""Exercise 3.2: calculate grayscale intensity and verify the information loss."""

import sys
from pathlib import Path

import cv2
import numpy as np

# Make the repository package importable when Python runs this file directly.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from Exercises.Chapter1.Solutions.Exercise1 import load_color


def predict_gray(bgr: tuple[int, int, int]) -> int:
    # Decode the tuple in BGR order before applying the published weights,
    # which are usually written in RGB order. The uint8 result is rounded.
    blue, green, red = bgr
    return round(.299 * red + .587 * green + .114 * blue)


def main() -> None:
    colors = [(0, 0, 255), (0, 255, 0), (255, 0, 0)]

    # Use a 1 × 3 image to make the three calculations visible and verify
    # that OpenCV agrees within one count of the hand calculation.
    test_pixels = np.array([colors], dtype=np.uint8)
    measured = cv2.cvtColor(test_pixels, cv2.COLOR_BGR2GRAY)[0]
    for label, bgr, actual in zip(("Red", "Green", "Blue"), colors, measured):
        expected = predict_gray(bgr)
        print(f"{label}: predicted {expected}, measured {actual}")
        if abs(int(actual) - expected) > 1:
            raise AssertionError(f"Unexpected grayscale value for {label}.")

    # Pure red and neutral gray have different color components. Match the
    # neutral patch's intensity to red's measured grayscale value, then
    # verify that converting them produces the same output byte.
    neutral = int(measured[0])
    pair = np.array([[colors[0], (neutral, neutral, neutral)]], dtype=np.uint8)
    collision = cv2.cvtColor(pair, cv2.COLOR_BGR2GRAY)[0]
    print(f"BGR {colors[0]} and {(neutral, neutral, neutral)} -> Gray {collision.tolist()}")
    if collision[0] != collision[1]:
        raise AssertionError("Expected the two different colors to collapse to one intensity.")

    bgr = load_color()
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    print(f"BGR  {bgr.shape}, {bgr.dtype}, {bgr.nbytes:,} bytes")
    print(f"Gray {gray.shape}, {gray.dtype}, {gray.nbytes:,} bytes")

    # The actual grayscale result keeps one byte per pixel. Expand it to
    # three equal channels only to assemble the side-by-side color preview.
    view = np.hstack((bgr, cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)))
    try:
        cv2.imshow("Left: BGR | Right: grayscale", view)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
