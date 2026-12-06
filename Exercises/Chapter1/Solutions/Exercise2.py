"""Exercise 1.2: draw into an image with NumPy indexing and slices."""

from pathlib import Path

import cv2
import numpy as np


OUTPUT_DIR = Path(__file__).resolve().parents[2] / "Exports" / "Solutions" / "Chapter1"


def build_squares() -> np.ndarray:
    # Each zero is one uint8 channel. Filling all three channels with 0 gives
    # black. The final axis is the three BGR channels of each pixel.
    image = np.zeros((512, 512, 3), dtype=np.uint8)

    # A point is written (x, y), but the array is indexed [y, x]. Set all
    # three channels together to put a white pixel outside the squares.
    image[200, 100] = (255, 255, 255)

    # A slice includes the start and excludes the stop. Each assignment
    # broadcasts one BGR tuple across a 100 × 100 rectangle without a loop.
    image[50:150, 50:150] = (0, 0, 255)       # Red
    image[50:150, 200:300] = (0, 255, 0)      # Green
    image[200:300, 200:300] = (255, 0, 0)     # Blue
    return image


def main() -> None:
    image = build_squares()

    # Sample the boundary as well as the interior. An off-by-one error can
    # draw an almost identical image and still make the square the wrong size.
    samples = {(100, 200): "white", (50, 50): "red first pixel", (149, 149): "red last pixel",
               (150, 150): "background", (250, 100): "green", (250, 250): "blue"}
    for (x, y), label in samples.items():
        print(f"{label:>17} at ({x:3}, {y:3}): {tuple(image[y, x].tolist())}")

    # PNG is lossless, so reloading preserves the exact channel values above.
    # Use a solution-specific output path to keep the practice export separate.
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / "generated_squares.png"
    if not cv2.imwrite(str(path), image):
        raise OSError(f"Could not write {path}")
    print(f"Saved {path}")


if __name__ == "__main__":
    main()
