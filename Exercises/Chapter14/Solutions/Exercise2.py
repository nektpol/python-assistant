"""Exercise 14.2: classify a complete horizontal gesture window."""

from .Exercise1 import Sample, summarize


def swipe(samples: list[Sample]) -> str | None:
    features = summarize(samples)
    if features is None:
        return None
    elapsed, dx, vertical_span, monotonic = features
    # Positions use one frame-normalized convention. These numbers belong
    # to this fixture and should be tuned or replaced for real users.
    if .18 <= elapsed <= .75 and abs(dx) >= .25 and vertical_span <= .09 and monotonic >= .85:
        return "Right" if dx > 0 else "Left"
    return None


def main() -> None:
    for direction, label in [(1, "Right"), (-1, "Left"), (0, None)]:
        path = [Sample(i / 25, (.5 + direction * i * .035, .5)) for i in range(11)]
        assert swipe(path) == label
        print(f"Direction {direction:+d}: {swipe(path)}")


if __name__ == "__main__":
    main()
