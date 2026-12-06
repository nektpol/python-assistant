"""Exercise 22.3: try the context-to-dispatch path with recording handlers."""

from Exercises.Chapter21.Solutions.Exercise2 import Command, Dispatcher
from .Exercise1 import Context
from .Exercise2 import Router


def main() -> None:
    router = Router()
    captured: list[Command] = []
    dispatcher = Dispatcher({"select": captured.append, "place_point": captured.append})
    for count, context in enumerate((Context.NEUTRAL, Context.NAVIGATION, Context.DRAWING, Context.NEUTRAL)):
        router.switch(context)
        action = router.resolve("pinch", router.generation)
        print(f"{context.name}: {action}")
        if action is not None:
            now = count * .1
            assert dispatcher.dispatch(Command(action, count, now), now) == "accepted"
    assert [command.name for command in captured] == ["select", "place_point"]


if __name__ == "__main__":
    main()
