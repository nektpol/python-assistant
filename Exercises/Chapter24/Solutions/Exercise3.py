"""Exercise 24.3: inspect cumulative costs in a small image pipeline."""

import cProfile
import pstats

import cv2

from Exercises.Chapter5.Solutions.Exercise2 import lit_target


def work(image, count: int) -> int:
    total = 0
    for _ in range(count):
        clean = cv2.GaussianBlur(image, (5, 5), 1)
        _, mask = cv2.threshold(clean, 120, 255, cv2.THRESH_BINARY_INV)
        total += cv2.countNonZero(mask)
    return total


def main() -> None:
    image, _ = lit_target()
    baseline = work(image, 30)
    profiler = cProfile.Profile()
    observed = profiler.runcall(work, image, 30)
    assert observed == baseline
    # Cumulative time includes work done by each function's callees.
    pstats.Stats(profiler).strip_dirs().sort_stats("cumulative").print_stats(8)


if __name__ == "__main__":
    main()
