"""Exercise 17.3: confirm that gaps cannot finish an old dwell."""

from .Exercise2 import events_for


def main() -> None:
    timeline = [(0., False), (.10, True), (.18, None), (.25, True),
                (.50, True), (.58, False), (.65, True), (1.2, True),
                (1.30, False), (1.36, True), (1.60, True)]
    events = events_for(timeline)
    # The missing sample invalidates the first run. The later .55-second
    # gap invalidates the second run even without an explicit None sample.
    assert events == [1.60]
    print(f"Only the new, fully observed hold emits at {events[0]:.2f}s.")


if __name__ == "__main__":
    main()
