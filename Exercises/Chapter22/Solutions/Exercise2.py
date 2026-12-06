"""Exercise 22.2: reject commands created under an earlier context."""

from .Exercise1 import Context, route


class Router:
    def __init__(self) -> None:
        self.active = Context.NEUTRAL
        self.generation = 0

    def switch(self, context: Context) -> None:
        if context is not self.active:
            self.active = context
            self.generation += 1

    def resolve(self, gesture: str, generation: int) -> str | None:
        # Even if the gesture name is valid in both modes, interpreting an
        # old queued observation under a new mode changes the user's intent.
        if generation != self.generation:
            return None
        return route(self.active, gesture)


def main() -> None:
    router = Router()
    router.switch(Context.NAVIGATION)
    earlier = router.generation
    assert router.resolve("pinch", earlier) == "select"
    router.switch(Context.DRAWING)
    assert router.resolve("pinch", earlier) is None
    assert router.resolve("pinch", router.generation) == "place_point"
    print(f"Discarded generation {earlier}; {router.active.name} is generation {router.generation}.")


if __name__ == "__main__":
    main()
