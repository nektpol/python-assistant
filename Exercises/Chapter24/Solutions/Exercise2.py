"""Exercise 24.2: measure one processing operation at two resolutions."""

from time import perf_counter_ns

import cv2
import numpy as np

from .Exercise1 import describe


def benchmark(image: np.ndarray) -> tuple[float, float, float]:
    times = []
    for index in range(45):
        start = perf_counter_ns()
        result = cv2.GaussianBlur(image, (7, 7), 1.5)
        finish = perf_counter_ns()
        if result.shape != image.shape:
            raise AssertionError("Unexpected output dimensions.")
        if index >= 5:
            times.append((finish - start) / 1e6)
    return describe(times)


def main() -> None:
    # Form both inputs before timing so the chosen operation is the only
    # workload in the measurements. Synthetic noise is repeatable.
    large = np.random.default_rng(23).integers(0, 256, (720, 1280), dtype=np.uint8)
    small = cv2.resize(large, (640, 360), interpolation=cv2.INTER_AREA)
    for image in (large, small):
        typical, tail, _ = benchmark(image)
        print(f"{image.shape[1]}×{image.shape[0]} ({image.size:,} pixels), p50 {typical:.3f} ms, p95 {tail:.3f} ms")


if __name__ == "__main__":
    main()
