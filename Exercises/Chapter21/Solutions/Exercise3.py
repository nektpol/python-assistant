"""Exercise 21.3: make repeated delivery harmless within a session."""

from .Exercise2 import Command, Dispatcher


class Once:
    def __init__(self, dispatcher: Dispatcher) -> None:
        self.dispatcher = dispatcher
        self.handled: set[int] = set()

    def dispatch(self, command: Command, now: float) -> str:
        if command.event_id in self.handled:
            return "duplicate"
        status = self.dispatcher.dispatch(command, now)
        # Rejected commands have not acted, so they do not consume the ID.
        if status == "accepted":
            self.handled.add(command.event_id)
        return status


def main() -> None:
    recorded: list[Command] = []
    once = Once(Dispatcher({"select": recorded.append}))
    command = Command("select", 7, .4)
    for result, expected in [(once.dispatch(command, .5), "accepted"),
                             (once.dispatch(command, .6), "duplicate"),
                             (once.dispatch(Command("select", 8, .6), .65), "accepted")]:
        assert result == expected
    assert [action.event_id for action in recorded] == [7, 8]
    print(recorded)


if __name__ == "__main__":
    main()
