"""Exercise 25.2: query the owner of the current foreground window."""

import ctypes
from ctypes import wintypes

from .Exercise1 import bind


def foreground_owner() -> tuple[int, int, int] | None:
    user = ctypes.WinDLL("user32", use_last_error=True)
    foreground = bind(user, "GetForegroundWindow", (), wintypes.HWND)
    owner = bind(user, "GetWindowThreadProcessId", (wintypes.HWND, ctypes.POINTER(wintypes.DWORD)), wintypes.DWORD)
    window = foreground()
    if not window:
        return None
    process = wintypes.DWORD()
    # Pass a pointer to caller-allocated storage. The function itself returns
    # the thread ID and puts the process ID into the output parameter.
    thread = owner(window, ctypes.byref(process))
    return (window, thread, process.value) if thread else None


def main() -> None:
    result = foreground_owner()
    if result is None:
        print("No foreground window owner was available for this session.")
    else:
        handle, thread, pid = result
        print(f"Foreground HWND 0x{handle:X}; thread {thread}; process {pid}")


if __name__ == "__main__":
    main()
