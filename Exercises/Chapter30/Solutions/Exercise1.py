"""Exercise 30.1: enumerate monitor rectangles and work areas on Windows."""

import ctypes
from ctypes import wintypes

from Exercises.Chapter25.Solutions.Exercise1 import bind
from Exercises.Chapter27.Solutions.Exercise2 import Bounds


class MonitorInfo(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("monitor", wintypes.RECT), ("work", wintypes.RECT),
                ("flags", wintypes.DWORD), ("device", wintypes.WCHAR * 32)]


def enumerate_monitors() -> list[tuple[str, Bounds, Bounds, bool]]:
    user = ctypes.WinDLL("user32", use_last_error=True)
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HANDLE, wintypes.HDC,
                                       ctypes.POINTER(wintypes.RECT), wintypes.LPARAM)
    walk = bind(user, "EnumDisplayMonitors", (wintypes.HDC, ctypes.POINTER(wintypes.RECT),
                                            callback_type, wintypes.LPARAM), wintypes.BOOL)
    read = bind(user, "GetMonitorInfoW", (wintypes.HANDLE, ctypes.POINTER(MonitorInfo)), wintypes.BOOL)
    monitors = []
    failures = []

    @callback_type
    def visit(handle, _dc, _rectangle, _data):
        info = MonitorInfo()
        info.size = ctypes.sizeof(info)
        if not read(handle, ctypes.byref(info)):
            # ctypes callbacks cannot propagate a Python exception directly
            # through Win32. Store the error and end the callback enumeration.
            failures.append(ctypes.get_last_error())
            return False
        monitors.append((info.device, Bounds(info.monitor.left, info.monitor.top, info.monitor.right, info.monitor.bottom),
                         Bounds(info.work.left, info.work.top, info.work.right, info.work.bottom), bool(info.flags & 1)))
        return True

    if not walk(None, None, visit, 0):
        raise ctypes.WinError(failures[0] if failures else ctypes.get_last_error())
    return monitors


def main() -> None:
    for name, screen, usable, primary in enumerate_monitors():
        print(f"{name}: screen={screen}, work={usable}, primary={primary}")


if __name__ == "__main__":
    main()
