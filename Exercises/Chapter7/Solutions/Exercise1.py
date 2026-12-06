"""Exercise 7.1: detect a target independently in every frame."""

import cv2
import numpy as np


def scene(index: int) -> tuple[np.ndarray, tuple[int, int] | None]:
    # Label the target at generation time so later exercises can distinguish
    # a real missed detection from an intentional absence.
    image = np.full((120, 224), 35, dtype=np.uint8)
    image[18, 188] = 255  # Bright noise below the minimum object size.
    target = None if 6 <= index <= 8 else (26 + 6 * index, 63)
    if target is not None:
        cv2.circle(image, target, 7, 235, -1)
    return image, target


def detect(gray: np.ndarray) -> tuple[float, float] | None:
    # Thresholding makes candidate pixels white. A connected component
    # groups neighbors into one region and gives us its area and centroid.
    mask = cv2.inRange(gray, 200, 255)
    _, _, stats, centers = cv2.connectedComponentsWithStats(mask, connectivity=8)
    candidates = [(int(row[cv2.CC_STAT_AREA]), index) for index, row in enumerate(stats[1:], 1)
                  if 100 <= row[cv2.CC_STAT_AREA] <= 180]
    if not candidates:
        return None  # Absence is explicit. (0, 0) could be a valid position.
    _, best = max(candidates)
    x, y = centers[best]
    return float(x), float(y)


def main() -> None:
    for frame_index in range(16):
        gray, truth = scene(frame_index)
        point = detect(gray)
        print(f"Frame {frame_index:2}: detector {point} | expected {truth}")
        if point != truth:
            raise AssertionError("Unexpected detection in the synthetic sequence.")


if __name__ == "__main__":
    main()
