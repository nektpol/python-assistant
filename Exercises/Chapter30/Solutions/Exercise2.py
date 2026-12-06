"""Exercise 30.2: convert monitor-local units to signed screen coordinates."""

from Exercises.Chapter27.Solutions.Exercise2 import Bounds


def screen_point(bounds: Bounds, local: tuple[float, float]) -> tuple[int, int]:
    u, v = local
    width, height = bounds.size
    if width <= 0 or height <= 0 or not (0 <= u < 1 and 0 <= v < 1):
        raise ValueError("Expected a point inside a nonempty monitor rectangle.")
    # Truncate the positive local offset before adding the signed origin.
    # This avoids accidental rounding toward zero on negative screen positions.
    return bounds.left + min(width - 1, int(u * width)), bounds.top + min(height - 1, int(v * height))


def main() -> None:
    left = Bounds(-1280, 0, 0, 1024)
    assert screen_point(left, (0., 0.)) == (-1280, 0)
    assert screen_point(left, (.999999, .999999)) == (-1, 1023)
    print(f"Center on left monitor: {screen_point(left, (.5, .5))}")
    try:
        screen_point(left, (1., .5))
    except ValueError:
        print("Rejected the exclusive right edge.")
    else:
        raise AssertionError("Expected the point outside the monitor to be rejected.")


if __name__ == "__main__":
    main()
