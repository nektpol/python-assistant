"""Exercise 3.3: select saturated red across the wrap in HSV hue."""

import cv2
import numpy as np


PATCH_SIZE = 100
RGB_PATCHES = (("Red near 179", (255, 0, 8)), ("Red near 0", (255, 8, 0)),
               ("Green", (0, 255, 0)), ("Gray", (128, 128, 128)),
               ("Faded red", (255, 200, 200)))


def build_patches() -> np.ndarray:
    image = np.empty((PATCH_SIZE, PATCH_SIZE * len(RGB_PATCHES), 3), dtype=np.uint8)
    for index, (_, color) in enumerate(RGB_PATCHES):
        left = index * PATCH_SIZE
        image[:, left:left + PATCH_SIZE] = color
    return image


def red_mask(hsv: np.ndarray) -> np.ndarray:
    # For default 8-bit HSV, hue wraps from 179 to 0. A red selection can
    # include both ends. S >= 120 rejects neutral gray and faded red, while
    # the V lower bound also rejects very dark pixels.
    low_hue = cv2.inRange(hsv, (0, 120, 60), (8, 255, 255))
    high_hue = cv2.inRange(hsv, (172, 120, 60), (179, 255, 255))

    # inRange produces one byte per pixel, either 0 or 255. OR combines the
    # two intervals and preserves the single-channel array's geometry.
    return cv2.bitwise_or(low_hue, high_hue)


def main() -> None:
    rgb = build_patches()

    # We built the source in RGB order, so the input encoding of the
    # conversion flag must also be RGB. A camera frame usually needs BGR2HSV.
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    mask = red_mask(hsv)
    selected = []
    for index, (label, _) in enumerate(RGB_PATCHES):
        y, x = PATCH_SIZE // 2, index * PATCH_SIZE + PATCH_SIZE // 2
        selected.append(bool(mask[y, x]))
        print(f"{label:12} HSV {tuple(hsv[y, x].tolist())} -> mask {mask[y, x]}")
    if selected != [True, True, False, False, False]:
        raise AssertionError("Expected only the two saturated red patches to pass.")

    # Convert the source to BGR to display its colors accurately. The binary
    # mask is naturally a single-channel preview and needs no reordering.
    try:
        cv2.imshow("RGB samples converted to BGR for display", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR))
        cv2.imshow("Red mask", mask)
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
