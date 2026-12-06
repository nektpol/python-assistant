"""Exercise 11.2: measure heading before and after mirroring."""

from math import atan2, degrees


def heading(start: tuple[float, float], end: tuple[float, float]) -> float:
    # Camera-image y points downward, so angles increase clockwise in this
    # convention. Inputs use pixel units on both axes.
    dx, dy = end[0] - start[0], end[1] - start[1]
    if dx == 0 and dy == 0:
        raise ValueError("A heading needs two distinct points.")
    return degrees(atan2(dy, dx))


def main() -> None:
    wrist, middle = (100., 160.), (150., 110.)
    width = 320
    mirrored = [(width - x, y) for x, y in (wrist, middle)]

    # A display reflection changes a screen heading. Carry physical handedness
    # as a separate observation, with the input convention recorded.
    physical_label = "Right (known fixture)"
    first, second = heading(wrist, middle), heading(*mirrored)
    assert first == -45 and second == -135
    print(f"{physical_label}: original heading {first:.0f}°; mirrored heading {second:.0f}°")


if __name__ == "__main__":
    main()
