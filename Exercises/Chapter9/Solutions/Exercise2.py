"""Exercise 9.2: remove wrist translation and express points in palm units."""

import numpy as np

from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY


def wrist_relative(points: np.ndarray) -> np.ndarray:
    # Subtract one origin from every joint, then choose a stable within-hand
    # baseline. This changes origin and scale while retaining the input axes.
    centered = points - points[0]
    palm_length = np.linalg.norm(centered[9])
    if not np.isfinite(palm_length) or palm_length < 1e-8:
        raise ValueError("The wrist-to-middle-base distance must be usable.")
    return centered / palm_length


def main() -> None:
    image_points = np.array(LANDMARK_XY) * (1280, 720)
    moved = image_points * 1.7 + (425, -40)
    baseline = wrist_relative(image_points)
    other = wrist_relative(moved)
    print(f"Wrist: {baseline[0]}; normalized index tip: {baseline[8].round(3)}")
    if not np.allclose(baseline, other):
        raise AssertionError("Wrist anchoring and scaling should remove the applied similarity changes.")
    print("The same shape is recovered after translation and uniform scaling.")


if __name__ == "__main__":
    main()
