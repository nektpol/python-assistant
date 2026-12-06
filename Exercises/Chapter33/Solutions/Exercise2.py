"""Exercise 33.2: record a radial menu command only on confirmation."""

from .Exercise1 import LABELS, sector


class MenuState:
    def __init__(self) -> None:
        self.active: int | None = None

    def hover(self, dx: float, dy: float) -> None:
        self.active = sector(dx, dy)

    def commit(self) -> str | None:
        # A confirmation consumes the selection; moving again can highlight
        # another sector without causing any command.
        label = LABELS[self.active] if self.active is not None else None
        self.cancel()
        return label

    def cancel(self) -> None:
        self.active = None


def main() -> None:
    menu = MenuState()
    menu.hover(-65, 0)
    assert menu.active == 2 and menu.commit() == "Back"
    assert menu.commit() is None
    menu.hover(0, 80)
    menu.cancel()
    assert menu.commit() is None
    print("Back committed once; canceled choice generated no label.")


if __name__ == "__main__":
    main()
