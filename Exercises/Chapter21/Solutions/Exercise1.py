"""Exercise 21.1: convert held observations into edge events."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Event:
    event_id: int
    seconds: float


def rising_edges(samples: list[tuple[float, bool | None]]) -> list[Event]:
    events = []
    armed = False
    for seconds, observation in samples:
        if observation is False:
            armed = True
        elif observation is None:
            armed = False
        elif armed:
            # One rising edge gets one stable identifier. Continued active
            # observations are simply the same held gesture.
            events.append(Event(len(events), seconds))
            armed = False
    return events


def main() -> None:
    samples = [(0., False), (.1, True), (.2, True), (.3, None), (.4, True), (.5, False), (.6, True)]
    events = rising_edges(samples)
    assert [event.seconds for event in events] == [.1, .6]
    print(events)


if __name__ == "__main__":
    main()
