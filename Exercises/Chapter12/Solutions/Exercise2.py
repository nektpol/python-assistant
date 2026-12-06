"""Exercise 12.2: estimate a projective map with a bad correspondence."""

import cv2
import numpy as np


def project(matrix: np.ndarray, points: np.ndarray) -> np.ndarray:
    # OpenCV returns projected 2D coordinates after the homogeneous divide.
    # Float inputs preserve calibration residuals smaller than one pixel.
    return cv2.perspectiveTransform(np.asarray(points, dtype=np.float64).reshape(-1, 1, 2), matrix).reshape(-1, 2)


def main() -> None:
    source = np.array([(x, y) for y in (20, 100, 180) for x in (20, 130, 240)], dtype=float)
    known = np.array([[1.1, .06, 30], [.02, .92, 12], [.0014, -.0006, 1]])
    observed = project(known, source)
    observed[4] += (45, -35)

    # RANSAC tries subsets and labels which pairs agree within the threshold.
    # The threshold uses units of the destination coordinates, here pixels.
    matrix, mask = cv2.findHomography(source, observed, cv2.RANSAC, 2.0)
    if matrix is None or mask is None or np.count_nonzero(mask) < 4:
        raise RuntimeError("Not enough consistent pairs to estimate the map.")
    rejected = np.flatnonzero(mask.ravel() == 0).tolist()
    assert rejected == [4]
    held_out = np.array([[75, 58], [187, 124]])
    residuals = np.linalg.norm(project(matrix, held_out) - project(known, held_out), axis=1)
    print(f"Rejected pair indices: {rejected}; held-out pixel errors: {residuals.round(5)}")
    assert residuals.max() < .001


if __name__ == "__main__":
    main()
