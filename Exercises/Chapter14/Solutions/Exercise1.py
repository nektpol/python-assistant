"""Exercise 14.1: extract motion features from ordered samples."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Sample:
    seconds: float
    point: tuple[float, float] | None


def summarize(samples: list[Sample]) -> tuple[float, float, float, float] | None:
    if len(samples) < 2 or any(sample.point is None for sample in samples):
        return None
    if any(b.seconds <= a.seconds or b.seconds - a.seconds > .15 for a, b in zip(samples, samples[1:])):
        return None  # Do not draw a synthetic path across an invalid timing gap.
    xs, ys = zip(*(sample.point for sample in samples))
    displacement = xs[-1] - xs[0]
    travel = sum(abs(b - a) for a, b in zip(xs, xs[1:]))
    monotonic = abs(displacement) / travel if travel else 0.
    return samples[-1].seconds - samples[0].seconds, displacement, max(ys) - min(ys), monotonic


def main() -> None:
    series = [Sample(i / 10, (i / 10, .45)) for i in range(5)]
    assert summarize(series) == (.4, .4, 0., 1.)
    assert summarize([series[0], series[0]]) is None
    assert summarize([series[0], Sample(.1, None), series[2]]) is None
    print(summarize(series))


if __name__ == "__main__":
    main()
