"""Exercise 26.2: create a paired mouse click without moving the pointer."""

from .Exercise1 import Input, Mouse, Payload


def mouse_click() -> tuple[Input, Input]:
    # Type 0 selects MOUSEINPUT. LEFTDOWN and LEFTUP are separate transitions.
    # With no move flag, dx/dy do not reposition the cursor.
    return tuple(Input(0, Payload(mouse=Mouse(0, 0, 0, flags, 0, 0))) for flags in (0x0002, 0x0004))


def main() -> None:
    records = mouse_click()
    assert [entry.kind for entry in records] == [0, 0]
    assert [entry.payload.mouse.flags for entry in records] == [2, 4]
    print("Constructed left-button down and up without sending them.")


if __name__ == "__main__":
    main()
