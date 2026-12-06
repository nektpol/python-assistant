"""Exercise 26.1: construct correctly aligned native keyboard records."""

import ctypes
from ctypes import wintypes


class Mouse(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("flags", wintypes.DWORD), ("time", wintypes.DWORD), ("extra", ctypes.c_size_t)]


class Keyboard(ctypes.Structure):
    _fields_ = [("vk", wintypes.WORD), ("scan", wintypes.WORD), ("flags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("extra", ctypes.c_size_t)]


class Hardware(ctypes.Structure):
    _fields_ = [("message", wintypes.DWORD), ("low", wintypes.WORD), ("high", wintypes.WORD)]


class Payload(ctypes.Union):
    _fields_ = [("mouse", Mouse), ("keyboard", Keyboard), ("hardware", Hardware)]


class Input(ctypes.Structure):
    _fields_ = [("kind", wintypes.DWORD), ("payload", Payload)]


def key_tap(key: int) -> tuple[Input, Input]:
    # Type 1 selects KEYBDINPUT. The second record sets KEYEVENTF_KEYUP.
    # Let the system supply timestamps by leaving time set to zero.
    return tuple(Input(1, Payload(keyboard=Keyboard(key, 0, flags, 0, 0))) for flags in (0, 2))


def main() -> None:
    records = key_tap(0x41)
    native_size = ctypes.sizeof(Input)
    assert native_size == (40 if ctypes.sizeof(ctypes.c_void_p) == 8 else 28)
    assert [record.payload.keyboard.flags for record in records] == [0, 2]
    print(f"Keyboard records: {len(records)}; INPUT size: {native_size} bytes")


if __name__ == "__main__":
    main()
