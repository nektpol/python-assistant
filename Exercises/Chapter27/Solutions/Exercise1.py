"""Exercise 27.1: find visible top-level windows owned by this process."""

import ctypes
from ctypes import wintypes
import os

from Exercises.Chapter25.Solutions.Exercise1 import bind


def visible_owned() -> list[int]:
    user = ctypes.WinDLL("user32", use_last_error=True)
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    enumerate_windows = bind(user, "EnumWindows", (callback_type, wintypes.LPARAM), wintypes.BOOL)
    visible = bind(user, "IsWindowVisible", (wintypes.HWND,), wintypes.BOOL)
    owner = bind(user, "GetWindowThreadProcessId", (wintypes.HWND, ctypes.POINTER(wintypes.DWORD)), wintypes.DWORD)
    handles = []

    @callback_type
    def visit(handle, _context):
        process = wintypes.DWORD()
        # A window may vanish during enumeration. A failed owner query makes
        # it unsuitable even if it appeared visible just before the query.
        if visible(handle) and owner(handle, ctypes.byref(process)) and process.value == os.getpid():
            handles.append(handle)
        return True

    if not enumerate_windows(visit, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    return handles


def main() -> None:
    print(f"Visible top-level windows owned by this process: {visible_owned()}")


if __name__ == "__main__":
    main()
