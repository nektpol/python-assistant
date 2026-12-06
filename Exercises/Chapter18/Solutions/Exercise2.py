"""Exercise 18.2: preserve a pinch state across a distance deadband."""

from math import isfinite


class Hysteresis:
    def __init__(self) -> None:
        self.state: bool | None = None

    def update(self, distance: float | None) -> bool | None:
        # A known state survives ambiguous distances. Loss of the observation
        # clears that state so it cannot silently carry into a new hand.
        if distance is None or not isfinite(distance) or distance < 0:
            self.state = None
        elif distance <= .20:
            self.state = True
        elif distance >= .32:
            self.state = False
        return self.state


def main() -> None:
    distances = [.40, .19, .23, .28, .31, .34, .27, .18, None, .25]
    filter_ = Hysteresis()
    states = [filter_.update(value) for value in distances]
    assert states == [False, True, True, True, True, False, False, True, None, None]
    print(list(zip(distances, states)))


if __name__ == "__main__":
    main()
