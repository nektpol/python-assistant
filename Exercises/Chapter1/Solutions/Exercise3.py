"""Exercise 1.3: generate independent horizontal and vertical color ramps."""

import cv2
import numpy as np

from .Exercise2 import OUTPUT_DIR


def build_gradient() -> np.ndarray:
    # A range of exactly 256 values fits uint8, including both endpoints 0
    # and 255. Store it once and use NumPy broadcasting to fill each plane.
    ramp = np.arange(256, dtype=np.uint8)
    image = np.zeros((256, 256, 3), dtype=np.uint8)

    # A 256 × 1 column broadcasts across all columns. Green changes with y.
    image[:, :, 1] = ramp[:, np.newaxis]

    # A 1 × 256 row broadcasts down all rows. Red changes with x.
    # Channel 0 is blue in OpenCV and stays at its initial value of zero.
    image[:, :, 2] = ramp[np.newaxis, :]
    return image


def main() -> None:
    image = build_gradient()
    for x, y in [(0, 0), (255, 0), (0, 255), (255, 255), (64, 128)]:
        print(f"({x:3}, {y:3}) -> BGR {tuple(image[y, x].tolist())}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "gradient.png"
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Could not write {path}")
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
