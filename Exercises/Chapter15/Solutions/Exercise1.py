"""Exercise 15.1: calculate a pinch gap in palm units."""

import numpy as np

from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY


def pinch_ratio(points: np.ndarray) -> float | None:
    gap = np.linalg.norm(points[4] - points[8])
    palm = np.linalg.norm(points[0] - points[9])
    # A missing or collapsed palm measurement must not signal a close pinch.
    if not np.isfinite(gap) or not np.isfinite(palm) or palm <= 1e-8:
        return None
    return float(gap / palm)


def main() -> None:
    hand = np.array(LANDMARK_XY) * (1280, 720)
    expected = pinch_ratio(hand)
    for scale in (.6, 1., 2.4):
        transformed = hand * scale + (25., -12.)
        ratio = pinch_ratio(transformed)
        assert np.isclose(ratio, expected)
        print(f"Scale {scale:.1f}: gap {np.linalg.norm(transformed[4] - transformed[8]):.1f} px, ratio {ratio:.3f}")


if __name__ == "__main__":
    main()
