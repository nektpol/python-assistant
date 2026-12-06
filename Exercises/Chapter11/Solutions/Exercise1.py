"""Exercise 11.1: construct a local orthonormal palm basis."""

import numpy as np


def unit(vector: np.ndarray) -> np.ndarray:
    length = np.linalg.norm(vector)
    if not np.isfinite(length) or length <= 1e-8:
        raise ValueError("An axis cannot be estimated from coincident or collinear points.")
    return vector / length


def palm_basis(wrist, index_base, middle_base, pinky_base) -> np.ndarray:
    # Across points from pinky toward index. Forward starts at the wrist.
    # Remove the across component from forward to make the two axes orthogonal.
    across = unit(index_base - pinky_base)
    rough_forward = middle_base - wrist
    forward = unit(rough_forward - np.dot(rough_forward, across) * across)
    normal = np.cross(across, forward)

    # Each column represents one local unit axis in the input coordinates.
    # This chosen axis order produces a right-handed mathematical basis.
    return np.column_stack((across, forward, normal))


def main() -> None:
    wrist, index, middle, pinky = np.array([[0, 0, 0], [1, 2, .5], [.1, 2, .6], [-1, 2, .5]])
    basis = palm_basis(wrist, index, middle, pinky)
    print(f"Basis (one axis per column):\n{basis.round(3)}")
    assert np.allclose(basis.T @ basis, np.eye(3))
    assert np.isclose(np.linalg.det(basis), 1)
    print(f"Middle base in palm coordinates: {(basis.T @ (middle - wrist)).round(3)}")


if __name__ == "__main__":
    main()
