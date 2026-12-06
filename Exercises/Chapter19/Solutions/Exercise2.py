"""Exercise 19.2: measure relative two-hand spread."""

from math import dist, isclose


def spread(start, current) -> float | None:
    if len(start) != 2 or len(current) != 2:
        return None
    baseline = dist(*start)
    # Both hands need a valid separation before the movement can be normalized.
    return dist(*current) / baseline if baseline > 1e-8 else None


def main() -> None:
    start = [(0., .4), (.4, .4)]
    moving = [(-.1, .4), (.5, .4)]
    ratio = spread(start, moving)
    assert isclose(ratio, 1.5) and ratio == spread(start, moving[::-1])
    assert spread([(0, 0), (0, 0)], moving) is None
    assert spread(start, [moving[0]]) is None
    print(f"Expanded to {ratio:.2f} times the starting distance.")


if __name__ == "__main__":
    main()
