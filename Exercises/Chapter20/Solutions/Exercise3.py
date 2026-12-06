"""Exercise 20.3: time stage boundaries in a small synchronous pipeline."""

from statistics import mean
from time import perf_counter_ns

from .Exercise1 import process, simulated_frame


def main() -> None:
    durations = []
    for sequence in range(30):
        start = perf_counter_ns()
        frame = simulated_frame(sequence)
        after_source = perf_counter_ns()
        result = process(frame)
        after_processing = perf_counter_ns()
        assert result.sequence == sequence and result.foreground == 600
        # The final stage here consumes the result without a GUI, so its
        # timing covers validation rather than window rendering.
        finish = perf_counter_ns()
        durations.append((after_source - start, after_processing - after_source, finish - after_processing))
    for label, samples in zip(("Source", "Mask", "Consumer"), zip(*durations)):
        print(f"{label:8}: {mean(samples) / 1e6:.4f} ms/iteration")


if __name__ == "__main__":
    main()
