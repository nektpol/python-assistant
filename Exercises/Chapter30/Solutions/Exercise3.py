"""Exercise 30.3: project a source point into a selected monitor."""

import numpy as np

from Exercises.Chapter12.Solutions.Exercise1 import design, fit_affine
from Exercises.Chapter27.Solutions.Exercise2 import Bounds
from .Exercise2 import screen_point


def main() -> None:
    source = np.array([[10, 10], [410, 10], [410, 210], [10, 210]], dtype=float)
    local_samples = (source - (10, 10)) / (400, 200)
    matrix = fit_affine(source, local_samples)
    local = tuple((design(np.array([[110, 160]])) @ matrix)[0].round(9))
    assert local == (.25, .75)
    monitors = [Bounds(-1280, 0, 0, 1024), Bounds(0, 0, 1920, 1080)]
    projected = [screen_point(monitor, local) for monitor in monitors]
    assert projected == [(-960, 768), (480, 810)]
    print(f"Same calibrated point {local} in two monitor rectangles: {projected}")


if __name__ == "__main__":
    main()
