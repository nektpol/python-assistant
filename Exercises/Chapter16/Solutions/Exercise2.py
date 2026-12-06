"""Exercise 16.2: inspect an isolated spike and a real transition."""

from collections import deque
from statistics import median

from .Exercise1 import Smoother


def main() -> None:
    readings = [1., 1., 1., 8., 1., 1., 4., 4., 4., 4.]
    samples = deque(maxlen=3)
    ema = Smoother(tau=.15)
    median_run, ema_run = [], []
    for index, value in enumerate(readings):
        samples.append(value)
        # Both filters are causal: all inputs have already been observed.
        median_run.append(median(samples))
        ema_run.append(ema.update(index * .05, value))
    assert median_run[3] == 1 and ema_run[3] > 1
    assert median_run[6] == 1 and median_run[7] == 4
    for index, (raw, mid, smooth) in enumerate(zip(readings, median_run, ema_run)):
        print(f"{index}: raw {raw:4.1f} | median {mid:4.1f} | EMA {smooth:4.2f}")


if __name__ == "__main__":
    main()
