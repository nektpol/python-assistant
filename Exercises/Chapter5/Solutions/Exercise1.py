"""Exercise 5.1: compare mean, Gaussian, and median filters on known noise."""

import cv2
import numpy as np

from Exercises.Chapter4.Solutions.Exercise2 import compare_images


def examples() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    # Keep a clean copy. This makes error measurement independent of whether
    # a particular blurred image happens to look pleasant in the preview.
    clean = np.full((144, 192), 55, dtype=np.uint8)
    clean[:, 96:] = 185
    clean[68:72, 15:78] = 220
    rng = np.random.default_rng(42)

    # Float arithmetic avoids uint8 overflow when a noise sample is negative
    # or pushes an intensity above 255. Clip before converting back.
    gaussian = np.clip(clean.astype(np.float32) + rng.normal(0, 18, clean.shape), 0, 255).astype(np.uint8)
    impulse = clean.copy()
    selected = rng.choice(clean.size, size=clean.size // 12, replace=False)
    impulse.ravel()[selected] = rng.choice([0, 255], size=selected.size)
    return clean, gaussian, impulse


def filters(image: np.ndarray) -> list[tuple[str, np.ndarray]]:
    # Use a 5 × 5 neighborhood in all cases. Box and Gaussian filters differ
    # in the weights they assign, while median selects an ordered sample.
    return [("Noisy", image), ("Mean", cv2.blur(image, (5, 5))),
            ("Gaussian", cv2.GaussianBlur(image, (5, 5), sigmaX=1.1)),
            ("Median", cv2.medianBlur(image, 5))]


def main() -> None:
    clean, gaussian, impulse = examples()
    try:
        for label, noisy in [("Gaussian noise", gaussian), ("Impulse noise", impulse)]:
            panels = filters(noisy)
            for name, result in panels:
                # Cast before subtraction. An unsigned difference would wrap.
                absolute_error = np.abs(result.astype(np.int16) - clean.astype(np.int16))
                # Measure the single-pixel step across the known edge. A low
                # score here means smoothing has spread out that transition.
                step = np.subtract(result[:48, 96], result[:48, 95], dtype=np.int16).mean()
                print(f"{label:14} | {name:8} | MAE {absolute_error.mean():5.2f} | edge step {step:6.2f}")
            cv2.imshow(label, compare_images([("Clean", clean), *panels]))
        cv2.waitKey(0)
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
