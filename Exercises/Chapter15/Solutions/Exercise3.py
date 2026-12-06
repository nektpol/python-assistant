"""Exercise 15.3: show a limit of normalizing a projected distance."""

import numpy as np

from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY
from .Exercise1 import pinch_ratio


def main() -> None:
    hand = np.array(LANDMARK_XY) * (1280, 720)
    baseline = pinch_ratio(hand)
    uniform = pinch_ratio(hand * 1.6)
    compressed = pinch_ratio(hand * (1., .4))
    # Axis compression changes direction-dependent lengths. It is an
    # illustration of unequal projection, not a complete camera model.
    assert np.isclose(baseline, uniform) and not np.isclose(baseline, compressed)
    print(f"Original {baseline:.3f}; uniform {uniform:.3f}; compressed y {compressed:.3f}")


if __name__ == "__main__":
    main()
