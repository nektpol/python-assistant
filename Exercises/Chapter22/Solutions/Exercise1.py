"""Exercise 22.1: route a gesture according to an application context."""

from enum import Enum, auto


class Context(Enum):
    NEUTRAL = auto()
    NAVIGATION = auto()
    DRAWING = auto()


BINDINGS = {Context.NAVIGATION: {"pinch": "select"}, Context.DRAWING: {"pinch": "place_point"}}


def route(context: Context, gesture: str) -> str | None:
    # Unsupported gestures and neutral mode fall through to no command.
    return BINDINGS.get(context, {}).get(gesture)


def main() -> None:
    outcomes = [route(context, "pinch") for context in Context]
    assert outcomes == [None, "select", "place_point"]
    print(dict(zip(Context, outcomes)))


if __name__ == "__main__":
    main()
