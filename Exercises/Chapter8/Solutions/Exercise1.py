"""Exercise 8.1: draw the 21-landmark topology from a reproducible fixture."""

import cv2
import numpy as np


LANDMARK_XY = ((.51, .84), (.42, .73), (.36, .65), (.30, .58), (.25, .51),
               (.40, .58), (.38, .44), (.37, .33), (.36, .23), (.50, .54),
               (.50, .38), (.50, .26), (.50, .16), (.60, .57), (.62, .43),
               (.63, .33), (.64, .25), (.69, .62), (.73, .52), (.76, .45), (.78, .39))
CHAINS = ((0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (0, 9, 10, 11, 12),
          (0, 13, 14, 15, 16), (0, 17, 18, 19, 20), (5, 9, 13, 17))


def pixel_point(x: float, y: float, width: int, height: int) -> tuple[int, int] | None:
    # Multiplication uses the matching frame axis. A point outside the frame
    # is left undrawn. Clamping it would move an invisible point to the border.
    return (int(x * width), int(y * height)) if 0 <= x < 1 and 0 <= y < 1 else None


def overlay(image: np.ndarray, landmarks: list[tuple[float, float]]) -> None:
    if len(landmarks) != 21:
        raise ValueError(f"Expected 21 landmarks, received {len(landmarks)}.")
    height, width = image.shape[:2]
    points = [pixel_point(x, y, width, height) for x, y in landmarks]
    for chain in CHAINS:
        for start, end in zip(chain, chain[1:]):
            if points[start] is not None and points[end] is not None:
                cv2.line(image, points[start], points[end], (90, 205, 255), 2)
    for index, point in enumerate(points):
        if point is None:
            continue
        cv2.circle(image, point, 4, (60, 235, 115), -1)
        if index in (0, 4, 8, 12, 16, 20):
            cv2.putText(image, str(index), (point[0] + 5, point[1] - 4), cv2.FONT_HERSHEY_SIMPLEX,
                        .45, (240, 240, 240), 1, cv2.LINE_AA)


def main() -> None:
    image = np.full((420, 540, 3), 24, dtype=np.uint8)
    overlay(image, list(LANDMARK_XY))
    print(f"Wrist index 0: {LANDMARK_XY[0]}; index fingertip 8: {LANDMARK_XY[8]}")
    try:
        cv2.imshow("Synthetic hand landmarks - wrist and tips indexed", image)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
