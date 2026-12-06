"""Exercise 20.1: keep frame identity when a processor returns derived data."""

from dataclasses import dataclass
from time import perf_counter_ns

import cv2
import numpy as np


@dataclass(frozen=True)
class Frame:
    sequence: int
    received_ns: int
    gray: np.ndarray


@dataclass(frozen=True)
class Observation:
    sequence: int
    received_ns: int
    foreground: int


def simulated_frame(sequence: int) -> Frame:
    pixels = np.zeros((96, 128), dtype=np.uint8)
    pixels[20:40, 35:65] = 220
    return Frame(sequence, perf_counter_ns(), pixels)


def process(frame: Frame) -> Observation:
    # Derived data should keep the source timestamp and frame sequence. This
    # also lets a caller discover whether a later result refers to stale input.
    mask = cv2.inRange(frame.gray, 180, 255)
    return Observation(frame.sequence, frame.received_ns, cv2.countNonZero(mask))


def main() -> None:
    frame = simulated_frame(42)
    result = process(frame)
    assert result == Observation(42, frame.received_ns, 600)
    print(result)


if __name__ == "__main__":
    main()
