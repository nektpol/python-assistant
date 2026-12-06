"""Exercise 21.2: dispatch a timestamped command to a registered handler."""

from dataclasses import dataclass
from collections.abc import Callable


@dataclass(frozen=True)
class Command:
    name: str
    event_id: int
    seconds: float


class Dispatcher:
    def __init__(self, handlers: dict[str, Callable[[Command], None]]) -> None:
        self.handlers = dict(handlers)

    def dispatch(self, command: Command, now: float) -> str:
        # A monotonic source uses one time base for both fields. The exercise
        # only accepts a command observed no more than 250 ms ago.
        age = now - command.seconds
        if not 0 <= age <= .25:
            return "invalid age"
        handler = self.handlers.get(command.name)
        if handler is None:
            return "unsupported"
        handler(command)
        return "accepted"


def main() -> None:
    recorded: list[Command] = []
    dispatch = Dispatcher({"select": recorded.append})
    assert dispatch.dispatch(Command("other", 0, 1.), 1.1) == "unsupported"
    assert dispatch.dispatch(Command("select", 1, 1.), 1.4) == "invalid age"
    assert dispatch.dispatch(Command("select", 2, 1.), 1.1) == "accepted"
    print(f"Recorded actions: {recorded}")


if __name__ == "__main__":
    main()
