"""Exercise 25.3: inspect last error and release an owned process handle."""

import ctypes
from ctypes import wintypes
import os

from .Exercise1 import bind


def main() -> None:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    open_process = bind(kernel, "OpenProcess", (wintypes.DWORD, wintypes.BOOL, wintypes.DWORD), wintypes.HANDLE)
    close_handle = bind(kernel, "CloseHandle", (wintypes.HANDLE,), wintypes.BOOL)
    process_query_limited_information = 0x1000

    owned = open_process(process_query_limited_information, False, os.getpid())
    if not owned:
        raise ctypes.WinError(ctypes.get_last_error())
    if not close_handle(owned):
        raise ctypes.WinError(ctypes.get_last_error())
    print("Opened and closed a process handle for the current process.")

    # Process ID zero is a documented invalid target for OpenProcess. Read
    # the captured error only on the failed branch.
    invalid = open_process(process_query_limited_information, False, 0)
    if invalid:
        close_handle(invalid)
        raise AssertionError("Unexpected handle for process ID zero.")
    print(f"Invalid process ID rejected with Win32 error {ctypes.get_last_error()}.")


if __name__ == "__main__":
    main()
