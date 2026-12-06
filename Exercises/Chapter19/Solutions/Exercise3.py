"""Exercise 19.3: detect paired onsets in a short time window."""


class Chord:
    def __init__(self) -> None:
        self.onsets: list[float | None] = [None, None]
        self.armed = False

    def update(self, seconds: float, left: bool | None, right: bool | None) -> bool:
        if left is None or right is None:
            self.armed = False
            self.onsets = [None, None]
            return False
        if not left and not right:
            self.armed = True
        for index, pressed in enumerate((left, right)):
            if not pressed:
                self.onsets[index] = None
            elif self.onsets[index] is None:
                self.onsets[index] = seconds
        first, second = self.onsets
        if self.armed and first is not None and second is not None and abs(first - second) <= .12:
            # Holding both stays silent until both sides release again.
            self.armed = False
            return True
        return False


def main() -> None:
    chord = Chord()
    timeline = [(0., False, False), (.04, True, False), (.28, True, True),
                (.31, False, False), (.40, True, False), (.44, None, True),
                (.47, True, True), (.52, False, False), (.61, False, True),
                (.68, True, True), (.80, True, True)]
    events = [seconds for seconds, left, right in timeline if chord.update(seconds, left, right)]
    assert events == [.68]
    print(f"Two-hand event at {events[0]:.2f}s")


if __name__ == "__main__":
    main()
