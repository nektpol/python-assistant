"""Exercise 17.1: turn a sampled pinch into one dwell-qualified event."""

from enum import Enum, auto


class State(Enum):
    WAIT_RELEASE = auto()
    ARMED = auto()
    CANDIDATE = auto()
    FIRED = auto()


class DwellPinch:
    def __init__(self) -> None:
        self.state = State.WAIT_RELEASE
        self.since = 0.
        self.last: float | None = None

    def update(self, seconds: float, pinched: bool | None) -> bool:
        if self.last is not None and seconds <= self.last:
            raise ValueError("Timestamps must increase.")
        if self.last is not None and seconds - self.last > .35:
            # A long interval gives no evidence that the pinch was continuous.
            self.state = State.WAIT_RELEASE
        self.last = seconds

        if pinched is None:
            self.state = State.WAIT_RELEASE
        elif not pinched:
            self.state = State.ARMED
        elif self.state is State.ARMED:
            self.state, self.since = State.CANDIDATE, seconds
        elif self.state is State.CANDIDATE and seconds - self.since >= .18:
            self.state = State.FIRED
            return True
        return False


def main() -> None:
    machine = DwellPinch()
    events = []
    for seconds, pinched in [(0., False), (.04, True), (.16, True), (.24, True), (.33, True)]:
        emitted = machine.update(seconds, pinched)
        print(f"{seconds:.2f} {machine.state.name}: {emitted}")
        if emitted:
            events.append(seconds)
    assert events == [.24]


if __name__ == "__main__":
    main()
