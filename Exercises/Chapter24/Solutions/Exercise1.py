"""Exercise 24.1: calculate typical, tail, and throughput measurements."""

from statistics import median, quantiles


def describe(milliseconds: list[float]) -> tuple[float, float, float]:
    if len(milliseconds) < 2 or any(value <= 0 for value in milliseconds):
        raise ValueError("Provide at least two positive frame times.")
    # Inclusive interpolation keeps the percentile within observed bounds.
    # FPS uses count divided by total duration, not a mean of reciprocal times.
    return median(milliseconds), quantiles(milliseconds, n=20, method="inclusive")[-1], (
        1000 * len(milliseconds) / sum(milliseconds))


def main() -> None:
    trace = [10., 11., 10., 12., 10., 11., 10., 70.]
    typical, p95, fps = describe(trace)
    assert p95 > typical and fps < 100
    print(f"{len(trace)} samples: p50={typical:.1f} ms, p95={p95:.1f} ms, throughput={fps:.1f} FPS")


if __name__ == "__main__":
    main()
