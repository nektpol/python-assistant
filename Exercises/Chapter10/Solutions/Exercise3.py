"""Exercise 10.3: use a signed image-plane turn to distinguish direction."""

from math import atan2, degrees, hypot


def signed_turn(first: tuple[float, float], second: tuple[float, float]) -> float | None:
    ax, ay = first
    bx, by = second
    if min(hypot(ax, ay), hypot(bx, by)) <= 1e-8:
        return None

    # The 2D determinant supplies a sign; the dot product supplies the cosine
    # term. atan2 uses both to preserve which way the vector turned.
    turn = degrees(atan2(ax * by - ay * bx, ax * bx + ay * by))
    # Positive y points down on images, so positive means clockwise here.
    return turn


def main() -> None:
    clockwise = signed_turn((1, 0), (0, 1))
    anticlockwise = signed_turn((1, 0), (0, -1))
    assert clockwise == 90 and anticlockwise == -90
    assert signed_turn((0, 0), (1, 0)) is None
    print(f"Right to down: {clockwise:+.0f}° | right to up: {anticlockwise:+.0f}°")


if __name__ == "__main__":
    main()
