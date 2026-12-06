"""Exercise 33.1: look up a radial menu sector by pointer displacement."""

from math import atan2, degrees, hypot


LABELS = ("Next", "Draw", "Back", "Pause")


def sector(dx: float, dy: float) -> int | None:
    radius = hypot(dx, dy)
    if not 35 <= radius <= 120:
        return None
    # Screen coordinates have y downward. Offset by half a sector so each
    # label is centered on its cardinal direction instead of beginning there.
    return int(((degrees(atan2(dy, dx)) + 45) % 360) // 90)


def main() -> None:
    directions = [(70, 0), (0, 70), (-70, 0), (0, -70), (0, 0), (150, 0)]
    decisions = [sector(*direction) for direction in directions]
    assert decisions == [0, 1, 2, 3, None, None]
    print([LABELS[index] if index is not None else "No choice" for index in decisions])


if __name__ == "__main__":
    main()
