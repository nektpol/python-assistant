"""Exercise 13.1: extract finger-extension features from landmark chains."""

import numpy as np

from Exercises.Chapter10.Solutions.Exercise2 import chain_angles


def extended(chain: np.ndarray, minimum_degrees: float = 165.) -> bool | None:
    # Both internal joints should be nearly straight in this simple
    # classifier. Degenerate coordinates make the whole feature unusable.
    angles = chain_angles(chain)
    return None if any(angle is None for angle in angles) else all(angle >= minimum_degrees for angle in angles)


def fixture(is_straight: bool) -> np.ndarray:
    return np.array([[0., 0.], [1., 0.], [2., 0.], [3., 0.]] if is_straight else
                    [[0., 0.], [1., 0.], [1., 1.], [0., 1.]])


def main() -> None:
    straight, bent, invalid = fixture(True), fixture(False), np.zeros((4, 2))
    features = [extended(chain) for chain in (straight, bent, invalid)]
    assert features == [True, False, None]
    print(f"Straight, curled, invalid: {features}")


if __name__ == "__main__":
    main()
