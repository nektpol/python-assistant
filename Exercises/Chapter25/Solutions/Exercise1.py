"""Exercise 25.1: declare a Win32 signature and query this process."""

import ctypes
from ctypes import wintypes
import os


def bind(library, name, arguments, result):
    function = getattr(library, name)
    # ctypes uses the declared native layout for argument conversion and
    # the return value. In particular, avoid default int on handle results.
    function.argtypes = arguments
    function.restype = result
    return function


def main() -> None:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    get_current_pid = bind(kernel, "GetCurrentProcessId", (), wintypes.DWORD)
    result = get_current_pid()
    assert result == os.getpid()
    print(f"Native and Python PID: {result}; pointer width: {8 * ctypes.sizeof(ctypes.c_void_p)} bits")


if __name__ == "__main__":
    main()
