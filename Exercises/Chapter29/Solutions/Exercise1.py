"""Exercise 29.1: compute active CPU fraction between two Windows samples."""

import ctypes
from ctypes import wintypes
from time import sleep

from Exercises.Chapter25.Solutions.Exercise1 import bind


def snapshot() -> tuple[int, int, int]:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    pointer = ctypes.POINTER(wintypes.FILETIME)
    query = bind(kernel, "GetSystemTimes", (pointer, pointer, pointer), wintypes.BOOL)
    idle, system, user = wintypes.FILETIME(), wintypes.FILETIME(), wintypes.FILETIME()
    if not query(ctypes.byref(idle), ctypes.byref(system), ctypes.byref(user)):
        raise ctypes.WinError(ctypes.get_last_error())
    # FILETIME splits a 64-bit count into two 32-bit words. Shift the high
    # word into its original position before combining it with the lower word.
    return tuple((item.dwHighDateTime << 32) | item.dwLowDateTime for item in (idle, system, user))


def fraction(first: tuple[int, int, int], second: tuple[int, int, int]) -> float:
    idle, kernel, user = (after - before for before, after in zip(first, second, strict=True))
    total = kernel + user
    if min(idle, kernel, user) < 0 or total <= 0 or idle > kernel:
        raise ValueError("Invalid system timing interval.")
    return (total - idle) / total


def main() -> None:
    assert fraction((0, 0, 0), (50, 80, 20)) == .5
    first = snapshot()
    sleep(.12)
    print(f"Active CPU in sample: {fraction(first, snapshot()):.1%}")


if __name__ == "__main__":
    main()
