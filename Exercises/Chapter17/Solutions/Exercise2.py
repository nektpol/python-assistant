"""Exercise 17.2: check rearming with a known gesture timeline."""

from .Exercise1 import DwellPinch


def events_for(timeline: list[tuple[float, bool | None]]) -> list[float]:
    machine = DwellPinch()
    return [time for time, sample in timeline if machine.update(time, sample)]


def main() -> None:
    # First hold is too short. The next two holds qualify and each ends
    # with a release before the next gesture can start.
    timeline = [(0., False), (.05, True), (.10, False), (.14, True), (.40, True),
                (.44, True), (.50, False), (.55, True), (.78, True)]
    events = events_for(timeline)
    print(f"Event timestamps: {events}")
    assert events == [.40, .78]


if __name__ == "__main__":
    main()
