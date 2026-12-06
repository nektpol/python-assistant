"""Exercise 19.1: solve a tiny two-track assignment."""

from math import dist


def assign(previous, observed, gate: float = .25):
    if len(previous) != 2 or len(observed) != 2:
        return None
    options = []
    for order in [(0, 1), (1, 0)]:
        distances = [dist(point, observed[index]) for point, index in zip(previous, order)]
        if max(distances) <= gate:
            options.append((sum(distances), order))
    options.sort()
    # Nearly tied assignments are ambiguous. A stable label should be kept
    # only when some evidence distinguishes the two correspondences.
    if not options or len(options) == 2 and options[1][0] - options[0][0] < .02:
        return None
    return tuple(observed[index] for index in options[0][1])


def main() -> None:
    earlier = [(0., .3), (1., .3)]
    result = assign(earlier, [(.91, .3), (.09, .3)])
    assert result == ((.09, .3), (.91, .3))
    assert assign(earlier, [(.50, .29), (.50, .31)], gate=1.) is None
    assert assign(earlier, [(.92, .3), (.41, .3)]) is None
    print(f"Assigned positions after detection order reversed: {result}")


if __name__ == "__main__":
    main()
