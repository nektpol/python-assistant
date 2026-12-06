"""Exercise 35.1: parse an interaction profile into validated data."""

from dataclasses import dataclass


GESTURES = {"pinch", "point", "swipe"}
ACTIONS = {"select", "place_point", "next", "disabled"}


@dataclass(frozen=True)
class Profile:
    name: str
    sensitivity: float
    bindings: tuple[tuple[str, str], ...]


def load_profile(document: object) -> Profile:
    # Validate outside the active session so a bad file has no side effects.
    if not isinstance(document, dict) or type(document.get("version")) is not int or document["version"] != 1:
        raise ValueError("Expected profile schema version 1.")
    name, sensitivity, bindings = document.get("name"), document.get("sensitivity"), document.get("bindings")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("A profile needs a name.")
    if type(sensitivity) not in (int, float) or not .1 <= sensitivity <= 2:
        raise ValueError("Sensitivity must be a finite number from 0.1 to 2.0.")
    if not isinstance(bindings, dict) or any(
        key not in GESTURES or not isinstance(action, str) or action not in ACTIONS
        for key, action in bindings.items()
    ):
        raise ValueError("Profile contains an unsupported gesture or command.")
    return Profile(name.strip(), float(sensitivity), tuple(sorted(bindings.items())))


def main() -> None:
    good = {"version": 1, "name": "Drawing", "sensitivity": .8, "bindings": {"pinch": "place_point"}}
    print(load_profile(good))
    for bad in [{**good, "version": 2}, {**good, "bindings": {"pinch": "unknown"}}]:
        try:
            load_profile(bad)
        except ValueError as error:
            print(error)
        else:
            raise AssertionError("Invalid profile accepted.")


if __name__ == "__main__":
    main()
