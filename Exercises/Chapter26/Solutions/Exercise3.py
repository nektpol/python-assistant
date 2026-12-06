"""Exercise 26.3: opt in to an interactive test of SendInput."""

import argparse
import ctypes
from ctypes import wintypes

from Exercises.Chapter25.Solutions.Exercise1 import bind
from .Exercise1 import Input, key_tap
from .Exercise2 import mouse_click


def sandbox() -> None:
    import tkinter as tk

    user = ctypes.WinDLL("user32", use_last_error=True)
    foreground = bind(user, "GetForegroundWindow", (), wintypes.HWND)
    ancestor = bind(user, "GetAncestor", (wintypes.HWND, wintypes.UINT), wintypes.HWND)
    cursor = bind(user, "GetCursorPos", (ctypes.POINTER(wintypes.POINT),), wintypes.BOOL)
    below = bind(user, "WindowFromPoint", (wintypes.POINT,), wintypes.HWND)
    inject = bind(user, "SendInput", (wintypes.UINT, ctypes.POINTER(Input), ctypes.c_int), wintypes.UINT)

    root = tk.Tk()
    root.title("JARVIS input sandbox")
    entry = tk.Entry(root, width=48)
    entry.pack(padx=18, pady=12)
    tk.Label(root, text="F8 types A. Hover over the pad and press F9 for a click.").pack(padx=18)
    pad = tk.Label(root, text="Mouse pad", bg="lightblue", width=33, height=3)
    pad.pack(pady=12)
    status = tk.StringVar(value="Ready")
    tk.Label(root, textvariable=status).pack(pady=8)
    pad.bind("<Button-1>", lambda _event: status.set("Mouse pad received a click."))
    root.update_idletasks()
    root_handle = ancestor(root.winfo_id(), 2)  # GA_ROOT finds Tk's outer window.

    def send(records: tuple[Input, Input], mouse: bool = False) -> None:
        array = (Input * len(records))(*records)
        if mouse:
            point = wintypes.POINT()
            if not cursor(ctypes.byref(point)) or below(point) != pad.winfo_id():
                status.set("Move the pointer onto the mouse pad.")
                return
        else:
            entry.focus_set()
        if not root_handle or foreground() != root_handle:
            status.set("Bring the sandbox to the foreground.")
            return
        ctypes.set_last_error(0)
        sent = inject(len(records), array, ctypes.sizeof(Input))
        if sent != len(records):
            error = ctypes.get_last_error()
            # If only the down transition was accepted, try to release it.
            if sent == 1:
                release = (Input * 1)(records[-1])
                inject(1, release, ctypes.sizeof(Input))
            status.set(f"Sent {sent}/{len(records)} records; Win32 error {error}.")
            return
        status.set(f"Sent {sent} paired records to the sandbox.")

    entry.focus_set()
    root.bind("<F8>", lambda _event: send(key_tap(0x41)))
    root.bind("<F9>", lambda _event: send(mouse_click(), mouse=True))
    root.mainloop()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--window", action="store_true", help="open the manual testing sandbox")
    args = parser.parse_args()
    if args.window:
        sandbox()
    else:
        print(f"Dry run: {len(key_tap(0x41))} keyboard and {len(mouse_click())} mouse records.")


if __name__ == "__main__":
    main()
