"""Exercise 29.3: sample telemetry at a deliberately bounded cadence."""

from time import perf_counter, sleep

from .Exercise1 import fraction, snapshot
from .Exercise2 import available_memory


def main() -> None:
    before, last = snapshot(), perf_counter()
    for _ in range(3):
        sleep(.1)
        now, current = perf_counter(), snapshot()
        total, available = available_memory()
        usage = fraction(before, current)
        print(f"Interval {now - last:.3f}s | CPU {usage:6.1%} | available {available / 1024**3:.2f}/{total / 1024**3:.2f} GiB")
        before, last = current, now


if __name__ == "__main__":
    main()
