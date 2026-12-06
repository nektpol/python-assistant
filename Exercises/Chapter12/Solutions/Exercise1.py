"""Exercise 12.1: fit a planar affine map from paired observations."""

import numpy as np


def design(points: np.ndarray) -> np.ndarray:
    # The constant column lets the model learn offsets as well as a blend
    # of coordinates. Every row must refer to the same physical point in both spaces.
    return np.column_stack((points, np.ones(len(points))))


def fit_affine(source: np.ndarray, target: np.ndarray) -> np.ndarray:
    coefficients, _, rank, _ = np.linalg.lstsq(design(source), target, rcond=None)
    if rank < 3:
        raise ValueError("Affine calibration needs at least three noncollinear pairs.")
    return coefficients


def main() -> None:
    source = np.array([[10, 10], [100, 10], [100, 80], [10, 80], [55, 45]], dtype=float)
    known = np.array([[1.1, .2], [-.1, 1.4], [14., -8.]])
    fitted = fit_affine(source, design(source) @ known)

    # Use a point that was absent from the fit to verify the mapping.
    held_out = np.array([[75., 52.]])
    predicted = design(held_out) @ fitted
    assert np.allclose(predicted, design(held_out) @ known)
    print(f"Fitted matrix:\n{fitted.round(3)}\nHeld-out point: {predicted[0].round(3)}")


if __name__ == "__main__":
    main()
