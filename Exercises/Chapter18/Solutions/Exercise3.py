"""Exercise 18.3: feed confident, hysteretic observations into dwell."""

from Exercises.Chapter17.Solutions.Exercise1 import DwellPinch
from .Exercise2 import Hysteresis


def main() -> None:
    gate, dwell = Hysteresis(), DwellPinch()
    timeline = [(0., .45, .90), (.05, .18, .90), (.15, .16, .40), (.24, .17, .91),
                (.40, .17, .91), (.46, .42, .94), (.52, .16, .94), (.65, .25, .92), (.74, .29, .95)]
    events = []
    for seconds, ratio, confidence in timeline:
        # Threshold the observation quality before interpreting the feature.
        state = gate.update(ratio if confidence >= .80 else None)
        if dwell.update(seconds, state):
            events.append(seconds)
    assert events == [.74]
    print(f"Only the confident continuous hold emitted an event: {events}")


if __name__ == "__main__":
    main()
