"""Exercise 6.1: convert pixel centers to normalized image coordinates."""

from math import floor


def normalize_pixel(x: int, y: int, width: int, height: int) -> tuple[float, float]:
    if not (0 <= x < width and 0 <= y < height):
        raise ValueError(f"Pixel ({x}, {y}) is outside {width} x {height}.")
    # Pixel indices count from zero. Add half a pixel to record the center
    # relative to the outside edge, then divide by the matching dimension.
    return (x + .5) / width, (y + .5) / height


def containing_pixel(u: float, v: float, width: int, height: int) -> tuple[int, int]:
    if width <= 0 or height <= 0 or not (0 <= u < 1 and 0 <= v < 1):
        raise ValueError("Coordinates must be within a nonempty image's half-open unit square.")
    # Recover the position in edge units, then choose the pixel cell that
    # contains it. Width and height have separate roles on non-square frames.
    return min(width - 1, floor(u * width)), min(height - 1, floor(v * height))


def main() -> None:
    width, height = 640, 360
    for point in [(0, 0), (639, 0), (0, 359), (639, 359), (121, 227)]:
        normalized = normalize_pixel(*point, width, height)
        restored = containing_pixel(*normalized, width, height)
        print(f"(x, y) {point} -> ({normalized[0]:.6f}, {normalized[1]:.6f}) -> {restored}")
        if restored != point:
            raise AssertionError("Normalizing and restoring a valid pixel changed its index.")

    # Exactly 1 is the outer right edge, past the last pixel cell.
    try:
        containing_pixel(1.0, .5, width, height)
    except ValueError as error:
        print(f"Right-edge point rejected: {error}")
    else:
        raise AssertionError("The exclusive edge must be rejected.")


if __name__ == "__main__":
    main()
