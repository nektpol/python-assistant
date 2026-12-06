"""Exercise 5.3: repair a binary color mask with opening and closing."""

import cv2
import numpy as np

from Exercises.Chapter4.Solutions.Exercise2 import compare_images


def synthetic_frame() -> tuple[np.ndarray, np.ndarray]:
    # Start with known object geometry. Then add defects that a color threshold
    # alone cannot distinguish from the real background or foreground.
    frame = np.full((128, 180, 3), 34, dtype=np.uint8)
    green = (45, 205, 55)
    frame[27:102, 47:138] = green
    reference = np.zeros(frame.shape[:2], dtype=np.uint8)
    reference[27:102, 47:138] = 255
    frame[60:63, 85:88] = 34  # Small dark hole in the object.
    frame[15, 20] = green     # Isolated bright foreground samples.
    frame[18, 152] = green
    frame[114, 110] = green
    return frame, reference


def mask_stages(frame: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    raw = cv2.inRange(hsv, (45, 100, 65), (85, 255, 255))
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))

    # Opening erodes then dilates. It removes isolated foreground pixels
    # while restoring the main rectangle in this controlled example.
    opened = cv2.morphologyEx(raw, cv2.MORPH_OPEN, kernel)
    # Closing reverses the order. The small hole is filled and the object's
    # outer boundary is restored as the expansion is eroded back.
    cleaned = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)
    return raw, opened, cleaned


def main() -> None:
    image, reference = synthetic_frame()
    stages = list(zip(("Raw HSV mask", "Opened", "Closed"), mask_stages(image)))
    for label, mask in stages:
        selected, expected = mask > 0, reference > 0
        print(f"{label:12} extra {np.count_nonzero(selected & ~expected):2}, missing {np.count_nonzero(expected & ~selected):2}")
    # A very large structuring element would remove real narrow features or
    # join nearby objects. The exact equality here is specific to this scene.
    if not np.array_equal(stages[-1][1], reference):
        raise AssertionError("Expected the two mask repairs to restore the test rectangle.")
    try:
        cv2.imshow("Color target", image)
        cv2.imshow("Mask preprocessing stages", compare_images([*stages, ("Reference", reference)]))
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
