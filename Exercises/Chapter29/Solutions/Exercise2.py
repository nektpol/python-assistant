"""Exercise 29.2: query physical-memory availability in GiB."""

import ctypes
from ctypes import wintypes

from Exercises.Chapter25.Solutions.Exercise1 import bind


class MemoryStatus(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("load", wintypes.DWORD),
                *[(field, ctypes.c_ulonglong) for field in ("total_phys", "avail_phys", "total_page",
                  "avail_page", "total_virtual", "avail_virtual", "avail_extended_virtual")]]


def available_memory() -> tuple[int, int]:
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    query = bind(kernel, "GlobalMemoryStatusEx", (ctypes.POINTER(MemoryStatus),), wintypes.BOOL)
    status = MemoryStatus()
    # The API checks the length field because the caller allocates the record.
    status.length = ctypes.sizeof(status)
    if not query(ctypes.byref(status)):
        raise ctypes.WinError(ctypes.get_last_error())
    return status.total_phys, status.avail_phys


def main() -> None:
    total, available = available_memory()
    assert 0 < available <= total
    print(f"Physical memory: {available / 1024**3:.2f} GiB available of {total / 1024**3:.2f} GiB")


if __name__ == "__main__":
    main()
