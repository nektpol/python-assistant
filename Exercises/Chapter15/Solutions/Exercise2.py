"""Exercise 15.2: make a pinch decision across apparent hand sizes."""

import numpy as np

from Exercises.Chapter8.Solutions.Exercise1 import LANDMARK_XY
from .Exercise1 import pinch_ratio


def main() -> None:
    open_hand = np.array(LANDMARK_XY) * (1280, 720)
    pinched = open_hand.copy()
    pinched[4] = pinched[8] + (8., 1.)
    for label, hand in [("open", open_hand), ("pinched", pinched)]:
        for scale in (.5, 1., 2.):
            ratio = pinch_ratio(hand * scale)
            assert ratio is not None
            # This threshold separates the synthetic samples. Use labeled
            # camera observations to choose a real operating value.
            prediction = "pinched" if ratio <= .22 else "open"
            assert prediction == label
            print(f"{scale:.1f} × {label}: {ratio:.3f} -> {prediction}")
    collapsed = pinched.copy()
    collapsed[9] = collapsed[0]
    assert pinch_ratio(collapsed) is None


if __name__ == "__main__":
    main()
