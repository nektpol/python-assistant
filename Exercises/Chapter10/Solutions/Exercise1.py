"""Exercise 10.1: find an interior angle from three points."""

from math import acos, degrees

import numpy as np


def joint_angle(a: np.ndarray, joint: np.ndarray, b: np.ndarray) -> float | None:
    # Both vectors point outward from the joint. This makes a straight
    # finger read as 180 degrees instead of zero.
    first, second = a - joint, b - joint
    first_length, second_length = np.linalg.norm(first), np.linalg.norm(second)
    if min(first_length, second_length) <= 1e-8:
        return None  # A zero-length segment has no defined direction.

    # Round-off can push a valid normalized dot product just outside [-1, 1].
    cosine = np.dot(first, second) / (first_length * second_length)
    return degrees(acos(float(np.clip(cosine, -1.0, 1.0))))


def main() -> None:
    joint = np.zeros(2)
    a = np.array([1., 0.])
    for b, expected in [([1., 0.], 0), ([0., 1.], 90), ([-1., 0.], 180), ([0., 0.], None)]:
        result = joint_angle(a, joint, np.array(b))
        print(f"second endpoint {b} -> {result} degrees")
        assert result == expected


if __name__ == "__main__":
    main()
