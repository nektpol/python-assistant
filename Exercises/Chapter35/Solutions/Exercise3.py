"""Exercise 35.3: activate a validated replacement and clear pending state."""

from .Exercise1 import Profile, load_profile


class Session:
    def __init__(self) -> None:
        self.active = Profile("Neutral", 1., ())
        self.generation = 0
        self.pending = None

    def activate(self, document: dict) -> None:
        # Complete validation before touching the in-memory session.
        candidate = load_profile(document)
        if candidate != self.active:
            self.active = candidate
            self.generation += 1
            self.pending = None


def main() -> None:
    session = Session()
    session.pending = "old pinch"
    valid = {"version": 1, "name": "Draw", "sensitivity": 1, "bindings": {"pinch": "place_point"}}
    try:
        session.activate({**valid, "sensitivity": 10})
    except ValueError:
        pass
    assert session.active.name == "Neutral" and session.pending is not None
    session.activate(valid)
    assert session.active.name == "Draw" and session.pending is None and session.generation == 1
    print(f"Activated {session.active.name}; generation {session.generation}.")


if __name__ == "__main__":
    main()
