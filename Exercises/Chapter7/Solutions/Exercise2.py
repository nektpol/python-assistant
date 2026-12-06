"""Exercise 7.2: search locally, mark misses, and reacquire globally."""

from dataclasses import dataclass

import numpy as np

from .Exercise1 import detect, scene


@dataclass(frozen=True)
class Step:
    point: tuple[float, float] | None
    search: str
    pixels_examined: int


class LocalTracker:
    def __init__(self) -> None:
        self.previous: tuple[float, float] | None = None
        self.misses = 0

    def update(self, gray: np.ndarray) -> Step:
        height, width = gray.shape
        if self.previous is None or self.misses >= 2:
            # A global sweep acquires a first target or recovers after the
            # local assumption stops being useful. It costs a larger search.
            image, left, top, method = gray, 0, 0, "global"
        else:
            x, y = map(round, self.previous)
            left, top = max(x - 18, 0), max(y - 18, 0)
            image = gray[top:min(y + 19, height), left:min(x + 19, width)]
            method = "local"

        local_point = detect(image)
        if local_point is None:
            # Retain the prior center only as a search hint. A miss returns
            # no measurement rather than presenting a stale point as current.
            self.misses += 1
            return Step(None, method, image.size)
        point = local_point[0] + left, local_point[1] + top
        self.previous, self.misses = point, 0
        return Step(point, method, image.size)


def main() -> None:
    tracker = LocalTracker()
    for index in range(16):
        frame, expected = scene(index)
        result = tracker.update(frame)
        print(f"{index:2} {result.search:6} examined {result.pixels_examined:5} pixels | "
              f"position {result.point} (expected {expected})")
        if result.point != expected:
            raise AssertionError(f"Tracking error at frame {index}.")


if __name__ == "__main__":
    main()
