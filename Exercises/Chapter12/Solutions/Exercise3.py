"""Exercise 12.3: accept or reject a calibration using held-out errors."""

import numpy as np

from .Exercise1 import design, fit_affine


def validate(predicted: np.ndarray, expected: np.ndarray, max_error: float) -> tuple[bool, float, float]:
    # Report both typical and worst error. A small average can hide an
    # unacceptable corner, so require every measured point to meet the bound.
    errors = np.linalg.norm(predicted - expected, axis=1)
    mean, worst = float(errors.mean()), float(errors.max())
    return bool(np.all(errors <= max_error)), mean, worst


def main() -> None:
    source = np.array([[0, 0], [200, 0], [200, 100], [0, 100]], dtype=float)
    expected_calibration = source * (1.3, .9) + (37., 20.)
    fit = fit_affine(source, expected_calibration)
    held_out = np.array([[50, 25], [130, 55], [180, 90]], dtype=float)
    expected = held_out * (1.3, .9) + (37., 20.)
    initial = validate(design(held_out) @ fit, expected, max_error=3.)

    # An intentional offset models a change after the calibration was taken.
    # Reuse the same held-out measurements to reveal the loss of alignment.
    after_shift = validate(design(held_out) @ fit, expected + (8., -3.), max_error=3.)
    print(f"Initial accepted/mean/worst: {initial}; after shift: {after_shift}")
    assert initial[0] and not after_shift[0]


if __name__ == "__main__":
    main()
