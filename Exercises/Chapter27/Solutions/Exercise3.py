"""Exercise 27.3: position a window owned by the course sandbox."""

import argparse
import ctypes
from ctypes import wintypes
import os

from Exercises.Chapter25.Solutions.Exercise1 import bind
from .Exercise2 import window_bounds


def move_owned(handle: int, x: int, y: int, width: int, height: int) -> None:
    user = ctypes.WinDLL("user32", use_last_error=True)
    owner = bind(user, "GetWindowThreadProcessId", (wintypes.HWND, ctypes.POINTER(wintypes.DWORD)), wintypes.DWORD)
    place = bind(user, "SetWindowPos", (wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                                     ctypes.c_int, ctypes.c_int, wintypes.UINT), wintypes.BOOL)
    owner_pid = wintypes.DWORD()
    if not owner(handle, ctypes.byref(owner_pid)) or owner_pid.value != os.getpid():
        raise ValueError("Choose a valid window owned by this process.")
    # SWP_NOZORDER and SWP_NOACTIVATE keep this geometry update from taking
    # focus or changing overlap order with other windows.
    if not place(handle, None, x, y, width, height, 0x0004 | 0x0010):
        raise ctypes.WinError(ctypes.get_last_error())


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", action="store_true")
    args = parser.parse_args()
    target = (100, 100, 520, 270)
    if not args.window:
        print(f"Dry run: x, y, width, height = {target}")
        return
    import tkinter as tk

    window = tk.Tk()
    window.title("JARVIS window sandbox")
    user = ctypes.WinDLL("user32")
    root_of = bind(user, "GetAncestor", (wintypes.HWND, wintypes.UINT), wintypes.HWND)

    def apply():
        handle = root_of(window.winfo_id(), 2)
        move_owned(handle, *target)
        print(f"New rectangle: {window_bounds(handle)}")

    tk.Button(window, text="Set sandbox bounds", command=apply).pack(padx=30, pady=25)
    window.mainloop()


if __name__ == "__main__":
    main()
