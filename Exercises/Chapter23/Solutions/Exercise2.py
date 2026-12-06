"""Exercise 23.2: make replacing a pending observation atomic."""

from threading import Lock


class LatestSlot:
    def __init__(self) -> None:
        self.lock = Lock()
        self.pending: int | None = None
        self.replaced = 0

    def publish(self, value: int) -> None:
        # The check, count, and replacement form one shared state transition.
        with self.lock:
            self.replaced += self.pending is not None
            self.pending = value

    def take(self) -> tuple[int | None, int]:
        with self.lock:
            value, self.pending = self.pending, None
            return value, self.replaced


def main() -> None:
    slot = LatestSlot()
    for index in (1, 2, 3):
        slot.publish(index)
    assert slot.take() == (3, 2)
    assert slot.take() == (None, 2)
    print("Consumed 3 once; values 1 and 2 were superseded.")


if __name__ == "__main__":
    main()
