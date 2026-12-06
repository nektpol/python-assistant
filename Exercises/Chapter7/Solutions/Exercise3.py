"""Exercise 7.3: compare two search strategies under identical conditions."""

from .Exercise1 import detect, scene
from .Exercise2 import LocalTracker, Step


def main() -> None:
    # Materialize frames and their truth once. Every strategy then sees the
    # same geometry and the same three-frame gap in visibility.
    frames = [scene(index) for index in range(24)]
    tracker = LocalTracker()
    studies = {
        "Global every frame": [Step(detect(frame), "global", frame.size) for frame, _ in frames],
        "Local with recovery": [tracker.update(frame) for frame, _ in frames],
    }
    for label, sequence in studies.items():
        pixels = sum(step.pixels_examined for step in sequence)
        errors = sum(step.point != expected for step, (_, expected) in zip(sequence, frames, strict=True))
        global_steps = sum(step.search == "global" for step in sequence)
        print(f"{label:20}: {errors} errors, {global_steps} global searches, {pixels:,} pixels examined")

    # Pixels examined are a measure of workload in this comparison. Actual
    # elapsed time additionally depends on memory layout and algorithm costs.
    assert sum(step.pixels_examined for step in studies["Local with recovery"]) < sum(
        step.pixels_examined for step in studies["Global every frame"])


if __name__ == "__main__":
    main()
